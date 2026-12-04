import json
from io import BytesIO
from urllib.error import HTTPError, URLError

import pytest

import app as cv_app
from backend import summary_feedback


SAMPLE_KEY = "sk-test-placeholder"
SAMPLE_INPUT = {"summary": "I am a dev", "target_role": "Python Developer"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(cv_app.app.config, "CV_AI_FEEDBACK", True)
    monkeypatch.setitem(cv_app.app.config, "CV_AI_PROVIDER", "openai")
    return cv_app.app.test_client()


def test_disabled_feature_hides_form_control_and_endpoint(client, monkeypatch):
    monkeypatch.setitem(cv_app.app.config, "CV_AI_FEEDBACK", False)
    assert b"AI feedback on your summary" not in client.get("/form").data
    assert client.post("/summary-feedback", json=SAMPLE_INPUT).status_code == 404


def test_feedback_sends_only_summary_role_and_one_time_key(client, monkeypatch):
    def feedback(summary, role, key):
        assert (summary, role, key) == ("I am a dev", "Python Developer", SAMPLE_KEY)
        return "Describe a project you built."

    monkeypatch.setattr(cv_app, "request_summary_feedback", feedback)
    assert b"AI feedback on your summary" in client.get("/form").data
    response = client.post(
        "/summary-feedback",
        json={**SAMPLE_INPUT, "email": "unused@example.com"},
        headers={"Authorization": f"Bearer {SAMPLE_KEY}"},
    )
    assert response.status_code == 200
    assert response.json == {"feedback": "Describe a project you built."}
    assert response.cache_control.no_store
    assert "Set-Cookie" not in response.headers


@pytest.mark.parametrize(("payload", "key", "message"), [
    ({"summary": " ", "target_role": "Python Developer"}, SAMPLE_KEY, "Enter a summary"),
    ({"summary": "a" * 2001, "target_role": "Python Developer"}, SAMPLE_KEY, "Enter a summary"),
    ({"summary": "About me", "target_role": []}, SAMPLE_KEY, "Choose a valid target role"),
    (SAMPLE_INPUT, "", "Enter a valid OpenAI API key"),
])
def test_invalid_input_is_rejected_before_provider_call(client, monkeypatch, payload, key, message):
    def unexpected_call(*args):
        pytest.fail("Invalid input reached the provider")

    monkeypatch.setattr(cv_app, "request_summary_feedback", unexpected_call)
    response = client.post(
        "/summary-feedback", json=payload, headers={"Authorization": f"Bearer {key}"},
    )
    assert response.status_code == 400
    assert message in response.json["error"]


def test_transport_and_request_size_checks(client):
    insecure = client.post(
        "/summary-feedback", base_url="http://cv.example.com", json=SAMPLE_INPUT,
    )
    assert insecure.status_code == 403
    too_large = client.post("/summary-feedback", json={"summary": "a" * (16 * 1024)})
    assert too_large.status_code == 413


def test_ollama_feedback_uses_no_key_and_only_sends_summary_and_role(client, monkeypatch):
    monkeypatch.setitem(cv_app.app.config, "CV_AI_PROVIDER", "ollama")
    monkeypatch.setitem(cv_app.app.config, "CV_OLLAMA_MODEL", "qwen2.5:1.5b")
    calls = []

    class MockOllama:
        def __init__(self, host, port, timeout):
            assert (host, port, timeout) == ("127.0.0.1", 11434, 45)

        def request(self, method, path, body, headers):
            assert (method, path, headers) == ("POST", "/api/chat", {"Content-Type": "application/json"})
            calls.append(json.loads(body))

        def getresponse(self):
            buffer = BytesIO(json.dumps({
                "message": {"content": json.dumps({"questions": ["What did you build?"]})},
            }).encode())
            buffer.status = 200
            return buffer

        def close(self):
            pass

    monkeypatch.setattr(summary_feedback, "HTTPConnection", MockOllama)
    assert b"OpenAI API key" not in client.get("/form").data
    response = client.post("/summary-feedback", json={**SAMPLE_INPUT, "email": "unused@example.com"})
    assert response.status_code == 200
    assert response.json == {"feedback": "• What did you build?"}
    assert response.cache_control.no_store
    assert calls[0]["model"] == "qwen2.5:1.5b"
    assert calls[0]["stream"] is False
    assert json.loads(calls[0]["messages"][-1]["content"]) == SAMPLE_INPUT


@pytest.mark.parametrize("output", [
    "invalid JSON",
    '{"questions": ["You built an application."]}',
    '{"questions": []}',
])
def test_ollama_rejects_non_question_output(monkeypatch, output):
    class MockOllama:
        def request(self, *args, **kwargs):
            pass

        def getresponse(self):
            buffer = BytesIO(json.dumps({"message": {"content": output}}).encode())
            buffer.status = 200
            return buffer

        def close(self):
            pass

    monkeypatch.setattr(summary_feedback, "HTTPConnection", lambda *args, **kwargs: MockOllama())
    with pytest.raises(summary_feedback.SummaryFeedbackError, match="unexpected response|usable questions"):
        summary_feedback.request_ollama_feedback(**SAMPLE_INPUT, model="qwen2.5:1.5b")


def test_ollama_unavailable_does_not_block_the_rest_of_the_app(client, monkeypatch):
    monkeypatch.setitem(cv_app.app.config, "CV_AI_PROVIDER", "ollama")

    class OfflineOllama:
        def request(self, *args, **kwargs):
            raise ConnectionRefusedError()

        def close(self):
            pass

    monkeypatch.setattr(summary_feedback, "HTTPConnection", lambda *args, **kwargs: OfflineOllama())
    response = client.post("/summary-feedback", json=SAMPLE_INPUT)
    assert response.status_code == 503
    assert "Ollama is unavailable" in response.json["error"]
    assert client.get("/form").status_code == 200


def test_openai_request_does_not_put_key_in_body_or_store_response(monkeypatch):
    def open_response(request, timeout):
        assert request.full_url == "https://api.openai.com/v1/responses"
        assert request.unredirected_hdrs == {"Authorization": f"Bearer {SAMPLE_KEY}"}
        assert timeout == 10
        payload = json.loads(request.data)
        assert payload["store"] is False
        assert json.loads(payload["input"]) == SAMPLE_INPUT
        assert SAMPLE_KEY.encode() not in request.data
        return BytesIO(json.dumps({"output": [{
            "type": "message", "content": [{"type": "output_text", "text": "Add a project."}],
        }]}).encode())

    monkeypatch.setattr(summary_feedback, "urlopen", open_response)
    assert summary_feedback.request_summary_feedback(**SAMPLE_INPUT, api_key=SAMPLE_KEY) == "Add a project."


@pytest.mark.parametrize(("provider_error", "status"), [(401, 400), (429, 429), (503, 502), (None, 502)])
def test_provider_errors_are_returned_without_provider_details(client, monkeypatch, provider_error, status):
    def fail(*args, **kwargs):
        detail = "Private provider error text"
        if provider_error is None:
            raise URLError(detail)
        raise HTTPError("https://api.openai.com", provider_error, detail, {}, BytesIO(detail.encode()))

    monkeypatch.setattr(summary_feedback, "urlopen", fail)
    response = client.post(
        "/summary-feedback", json=SAMPLE_INPUT, headers={"Authorization": f"Bearer {SAMPLE_KEY}"},
    )
    assert response.status_code == status
    assert response.json["error"]
    assert b"Private provider error text" not in response.data
    assert SAMPLE_KEY.encode() not in response.data
