import os
import re
from contextlib import suppress
from pathlib import Path
from secrets import token_hex
from urllib.parse import urlsplit
from uuid import uuid4

from dotenv import load_dotenv
from flask import Flask, abort, jsonify, make_response, render_template, request, send_from_directory, session, url_for
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from backend.cv_analyzer import DEFAULT_TARGET_ROLE, ROLE_SKILLS, analyze_cv
from backend.cv_data import build_cv
from backend.pdf_generator import generate_cv_pdf
from backend.summary_feedback import (
    DEFAULT_OLLAMA_MODEL,
    MAX_SUMMARY_LENGTH,
    SummaryFeedbackError,
    request_ollama_feedback,
    request_summary_feedback,
)

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or token_hex(32)
app.config["CV_AI_FEEDBACK"] = os.environ.get("CV_AI_FEEDBACK") == "1"
app.config["CV_AI_PROVIDER"] = os.environ.get("CV_AI_PROVIDER", "ollama")
app.config["CV_OLLAMA_MODEL"] = os.environ.get("CV_OLLAMA_MODEL") or DEFAULT_OLLAMA_MODEL

PDF_DIR = Path(app.instance_path) / "generated_pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)

TEMPLATE_OPTIONS = {
    "professional": "Professional — classic single column",
    "modern": "Modern — contemporary two-column style",
    "minimalist": "Minimalist — clean and restrained",
    "ats_friendly": "ATS-friendly — simple, readable structure",
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/form")
def form():
    return render_cv_form()


def render_cv_form(errors=(), status=200):
    response = make_response(render_template(
        "form.html",
        errors=errors,
        fields=request.form,
        template_options=TEMPLATE_OPTIONS,
        target_roles=ROLE_SKILLS,
        default_role=DEFAULT_TARGET_ROLE,
        ai_provider=app.config["CV_AI_PROVIDER"] if app.config["CV_AI_FEEDBACK"] else None,
        max_summary_length=MAX_SUMMARY_LENGTH,
    ), status)
    response.cache_control.no_store = True
    return response


@app.post("/summary-feedback")
def summary_feedback():
    if not app.config["CV_AI_FEEDBACK"]:
        abort(404)
    provider = app.config["CV_AI_PROVIDER"]
    if provider not in {"ollama", "openai"}:
        return jsonify(error="The AI provider is not configured."), 503

    loopback = (
        urlsplit(request.host_url).hostname in {"localhost", "127.0.0.1", "::1"}
        and request.remote_addr in {"127.0.0.1", "::1"}
    )
    if not (request.is_secure or loopback):
        return jsonify(error="AI feedback requires HTTPS outside localhost."), 403

    request.max_content_length = 16 * 1024
    try:
        data = request.get_json(silent=True)
    except RequestEntityTooLarge:
        return jsonify(error="The AI feedback request is too large."), 413
    if not isinstance(data, dict):
        return jsonify(error="Send the summary and target role as JSON."), 400

    summary = data.get("summary")
    if not isinstance(summary, str) or not 0 < len(summary.strip()) <= MAX_SUMMARY_LENGTH:
        return jsonify(error=f"Enter a summary of 1 to {MAX_SUMMARY_LENGTH} characters."), 400

    target_role = data.get("target_role")
    if not isinstance(target_role, str) or target_role not in ROLE_SKILLS:
        return jsonify(error="Choose a valid target role."), 400

    try:
        if provider == "ollama":
            feedback = request_ollama_feedback(summary.strip(), target_role, app.config["CV_OLLAMA_MODEL"])
        else:
            authorization = request.authorization
            api_key = authorization.token if authorization and authorization.type == "bearer" else None
            if not api_key or not re.fullmatch(r"sk-[A-Za-z0-9_-]{1,509}", api_key):
                return jsonify(error="Enter a valid OpenAI API key."), 400
            feedback = request_summary_feedback(summary.strip(), target_role, api_key)
    except SummaryFeedbackError as error:
        return jsonify(error=str(error)), error.status

    response = jsonify(feedback=feedback)
    response.cache_control.no_store = True
    return response


@app.route("/submit", methods=["POST"])
def submit():
    cv, errors = build_cv(request.form)
    selected_template = request.form.get("template_name", "professional")
    target_role = request.form.get("target_role", DEFAULT_TARGET_ROLE)

    if selected_template not in TEMPLATE_OPTIONS:
        errors.append("Please choose a valid CV template.")

    if target_role not in ROLE_SKILLS:
        errors.append("Please choose a valid target role.")

    if errors:
        return render_cv_form(errors, 400)

    pdf_id = uuid4().hex
    pdf_path = PDF_DIR / f"{pdf_id}.pdf"
    result = analyze_cv(cv, target_role)

    try:
        generate_cv_pdf(
            cv,
            template_name=selected_template,
            output_path=str(pdf_path),
        )
    except (OSError, ValueError, RuntimeError):
        app.logger.error("PDF generation failed for the %s layout", selected_template)
        with suppress(OSError):
            pdf_path.unlink(missing_ok=True)
        return render_cv_form(["We couldn't generate the PDF. Please try again."], 500)

    # Keep the ID in the signed session; all file access still goes through
    # routes that verify this session owns the generated PDF.
    session["cv_pdf_id"] = pdf_id
    session["cv_pdf_name"] = cv.get("personal", {}).get("name", "Your CV")
    response = make_response(render_template(
        "preview.html",
        cv=cv,
        result=result,
        pdf_name=session["cv_pdf_name"],
        preview_url=url_for("preview_pdf", pdf_id=pdf_id),
        download_url=url_for("download_pdf", pdf_id=pdf_id),
        selected_template=TEMPLATE_OPTIONS[selected_template],
    ))
    response.cache_control.no_store = True
    return response


@app.route("/preview/<pdf_id>")
def preview_pdf(pdf_id):
    return serve_pdf(pdf_id)


@app.route("/download/<pdf_id>")
def download_pdf(pdf_id):
    return serve_pdf(pdf_id, as_attachment=True)


def serve_pdf(pdf_id, as_attachment=False):
    if session.get("cv_pdf_id") != pdf_id:
        abort(404)
    filename = secure_filename(session.get("cv_pdf_name", "")) or "CV"
    response = send_from_directory(
        PDF_DIR,
        f"{pdf_id}.pdf",
        mimetype="application/pdf",
        as_attachment=as_attachment,
        download_name=f"{filename}.pdf" if as_attachment else None,
    )
    response.cache_control.no_store = True
    return response


if __name__ == "__main__":
    app.run()
