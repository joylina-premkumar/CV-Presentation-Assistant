
from flask import Flask, render_template, request
from backend.cv_data import build_cv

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

    # Temporary output for testing.
    print("\nCV DATA RECEIVED:")
    print(cv)

    return render_template(
        "form.html",
        submitted=True
    )


if __name__ == "__main__":
    app.run(debug=True)
