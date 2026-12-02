import os
from dotenv import load_dotenv
from flask import Flask

load_dotenv()

from pathlib import Path
from uuid import uuid4

from flask import Flask, abort, render_template, request, send_from_directory, session, url_for
from werkzeug.utils import secure_filename

from backend.cv_data import build_cv
from backend.pdf_generator import generate_cv_pdf

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-fallback-key")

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
    return render_template("form.html", template_options=TEMPLATE_OPTIONS)


@app.route("/submit", methods=["POST"])
def submit():
    cv, errors = build_cv(request.form)
    selected_template = request.form.get("template_name", "professional")

    if selected_template not in TEMPLATE_OPTIONS:
        errors.append("Please choose a valid CV template.")

    if errors:
        return render_template(
            "form.html",
            errors=errors,
            template_options=TEMPLATE_OPTIONS,
            selected_template=selected_template,
        ), 400

    # Use a unique filename per submission so simultaneous users cannot overwrite
    # each other's generated files.
    pdf_id = uuid4().hex
    pdf_filename = secure_filename(f"{pdf_id}.pdf")
    pdf_path = PDF_DIR / pdf_filename

    try:
        generate_cv_pdf(
            cv,
            template_name=selected_template,
            output_path=str(pdf_path),
        )
    except (ValueError, RuntimeError) as exc:
        app.logger.exception("PDF generation failed")
        return render_template(
            "form.html",
            errors=[f"We couldn't generate the PDF. Please try again. ({exc})"],
            template_options=TEMPLATE_OPTIONS,
            selected_template=selected_template,
        ), 500

    # Keep the ID in the signed session; all file access still goes through
    # routes that verify this session owns the generated PDF.
    session["cv_pdf_id"] = pdf_id
    session["cv_pdf_name"] = cv.get("personal", {}).get("name", "Your CV")
    return render_template(
        "preview.html",
        pdf_name=session["cv_pdf_name"],
        preview_url=url_for("preview_pdf", pdf_id=pdf_id),
        download_url=url_for("download_pdf", pdf_id=pdf_id),
        selected_template=TEMPLATE_OPTIONS[selected_template],
    )


@app.route("/preview/<pdf_id>")
def preview_pdf(pdf_id):
    if session.get("cv_pdf_id") != pdf_id:
        abort(404)
    return send_from_directory(PDF_DIR, f"{pdf_id}.pdf", mimetype="application/pdf")


@app.route("/download/<pdf_id>")
def download_pdf(pdf_id):
    if session.get("cv_pdf_id") != pdf_id:
        abort(404)
    filename = secure_filename(f"{session.get('cv_pdf_name', 'CV')}.pdf") or "CV.pdf"
    return send_from_directory(
        PDF_DIR,
        f"{pdf_id}.pdf",
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    app.run(debug=True)