import re
from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfReader
from werkzeug.datastructures import MultiDict

import app as cv_app


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(cv_app, "PDF_DIR", tmp_path)
    monkeypatch.setitem(cv_app.app.config, "TESTING", True)
    return cv_app.app


@pytest.mark.parametrize("path", ["/", "/form"])
def test_pages_render(app, path):
    response = app.test_client().get(path)
    assert response.status_code == 200
    assert response.mimetype == "text/html"


@pytest.mark.parametrize("row_count", [1, 2])
def test_repeatable_sections_render_once(app, row_count):
    client = app.test_client()
    repeatable_fields = (
        "education_degree", "skills", "project_title", "achievement_title", "experience_role",
    )
    if row_count == 1:
        response = client.get("/form")
        assert response.status_code == 200
    else:
        response = client.post("/submit", data={
            field: ["First entry", "Second entry"] for field in repeatable_fields
        })
        assert response.status_code == 400

    assert response.data.count(b"data-entry-section>") == len(repeatable_fields)
    for field in repeatable_fields:
        assert response.data.count(f'name="{field}"'.encode()) == row_count
    if row_count == 2:
        for value in (b'value="First entry"', b'value="Second entry"'):
            assert response.data.count(value) == len(repeatable_fields)


def test_invalid_submission_preserves_fields_without_generating_pdf(app, tmp_path):
    response = app.test_client().post("/submit", data=MultiDict({
        "name": "Asha Kumar",
        "email": "invalid",
        "skills": ["Python", "SQL"],
        "project_title": "Library Tracker",
        "template_name": "modern",
        "target_role": "Data Analyst",
    }))
    assert response.status_code == 400
    for value in (
        b"Enter a valid email address.", b"complete all fields in projects",
        b'value="Asha Kumar"', b'value="Python"', b'value="SQL"',
        b'value="modern" selected', b'value="Data Analyst" selected',
    ):
        assert value in response.data
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(("field", "message"), [
    ("template_name", b"choose a valid CV template"),
    ("target_role", b"choose a valid target role"),
])
def test_submit_rejects_unknown_choices(app, tmp_path, field, message):
    response = app.test_client().post("/submit", data={
        "name": "Asha Kumar", "email": "asha@example.com", field: "unknown",
    })
    assert response.status_code == 400
    assert message in response.data
    assert list(tmp_path.iterdir()) == []


def test_submit_preview_and_attachment_use_same_pdf(app):
    owner = app.test_client()
    response = owner.post("/submit", data={
        "name": "Asha Kumar", "email": "asha@example.com",
        "template_name": "modern", "target_role": "Data Analyst",
    })
    assert response.status_code == 200
    assert response.cache_control.no_store
    assert b"13 out of 100" in response.data
    assert b"Data Analyst" in response.data

    match = re.search(rb"/preview/([0-9a-f]{32})", response.data)
    assert match is not None
    pdf_id = match.group(1).decode()
    assert f"/download/{pdf_id}".encode() in response.data

    preview = owner.get(f"/preview/{pdf_id}")
    download = owner.get(f"/download/{pdf_id}")
    assert preview.status_code == download.status_code == 200
    assert preview.mimetype == download.mimetype == "application/pdf"
    assert preview.cache_control.no_store and download.cache_control.no_store
    assert preview.headers["Content-Disposition"].startswith("inline;")
    assert download.headers["Content-Disposition"] == "attachment; filename=Asha_Kumar.pdf"
    assert preview.data == download.data
    assert "Asha Kumar" in PdfReader(BytesIO(download.data)).pages[0].extract_text()

    other = app.test_client()
    assert other.get(f"/preview/{pdf_id}").status_code == 404
    assert other.get(f"/download/{pdf_id}").status_code == 404


@pytest.mark.parametrize(("summary", "message"), [
    ("I am a dev", b"Professional summary: Add more detail relevant to the Data Analyst role."),
    (
        "I build Python tools for student teams and school libraries",
        b"No description improvements flagged by the basic checks.",
    ),
])
def test_results_show_professional_summary_feedback(app, summary, message):
    response = app.test_client().post("/submit", data={
        "name": "Asha Kumar", "email": "asha@example.com", "summary": summary,
        "target_role": "Data Analyst",
    })
    assert response.status_code == 200
    assert message in response.data
    assert b"Your descriptions look good!" not in response.data


def test_failed_pdf_generation_keeps_inputs_and_removes_partial_file(app, tmp_path, monkeypatch):
    def fail_write(cv, template_name, output_path):
        Path(output_path).write_bytes(b"partial PDF")
        raise OSError("example filesystem error")

    monkeypatch.setattr(cv_app, "generate_cv_pdf", fail_write)
    response = app.test_client().post("/submit", data={
        "name": "Asha Kumar", "email": "asha@example.com",
    })
    assert response.status_code == 500
    assert b"generate the PDF" in response.data
    assert b'value="Asha Kumar"' in response.data
    assert b"example filesystem error" not in response.data
    assert list(tmp_path.iterdir()) == []
