
from flask import Flask, render_template, request
from backend.cv_data import build_cv
from backend.pdf_generator import generate_cv_pdf

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/form")
def form():
    return render_template("form.html")


@app.route("/submit", methods=["POST"])
def submit():
    cv, errors = build_cv(request.form)

    if errors:
        return render_template(
            "form.html",
            errors=errors
        )
        
    selected_template = request.form.get(
    "template_name",
    "professional"
    )

    pdf_path = generate_cv_pdf(
        cv,
        template_name=selected_template,
        output_path="generated_cv.pdf"
    )

    # Temporary output for testing.
    print("\nCV DATA RECEIVED:")
    print(cv)

    return render_template(
        "form.html",
        submitted=True
    )


if __name__ == "__main__":
    app.run(debug=True)
