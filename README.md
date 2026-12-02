# CV Presentation Assistant

A Flask web application for collecting CV details, analyzing CV content, choosing a layout, and generating a downloadable PDF. The PDF generator supports four layouts: **Professional**, **Modern**, **Minimalist**, and **ATS-friendly**.

The web workflow runs from the form through PDF preview and download, with CV analysis on the results page.

## Features

- Collect personal details, education, skills, projects, achievements, and experience.
- Validate required information before processing a CV.
- Choose one of four PDF templates.
- Generate a PDF and preview it in the browser.
- Download the generated PDF.
- Analyze CV completeness and provide suggestions for the selected target role.

## Requirements

- Python 3.10 or newer recommended.
- `pip`.

Dependencies are listed in `requirements.txt`. The PDF workflow needs Flask and ReportLab.

## Setup

From the repository root, create and activate a virtual environment.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If your current branch's `requirements.txt` does not yet list ReportLab, install it with:

```bash
python -m pip install reportlab
```

## Run the Flask app

From the repository root:

```bash
python app.py
```

Open the local address printed by Flask (normally `http://127.0.0.1:5000/`). Open the CV form, enter a name and email, select a PDF layout and target role, and generate the CV. The results page includes the PDF preview, download button, completeness score, and suggestions.

Debug mode defaults to off. To enable it locally, set `FLASK_DEBUG=1`. The app generates a session key on startup unless `SECRET_KEY` is set. Use a stable secret from your deployment environment when running multiple workers or preserving sessions across restarts.

## PDF generation

The generator's public interface is:

```python
from backend.pdf_generator import generate_cv_pdf

output_path = generate_cv_pdf(
    cv,
    template_name="professional",
    output_path="generated_cv.pdf",
)
```

Accepted `template_name` values:

- `professional`
- `modern`
- `minimalist`
- `ats_friendly`

The generator expects the dictionary returned by `backend.cv_data.build_cv(form)`. Its primary shape is:

```python
{
    "personal": {
        "name": "",
        "email": "",
        "phone": "",
        "location": "",
        "linkedin": "",
        "github": "",
        "summary": "",
    },
    "education": [{"degree": "", "institution": "", "year": ""}],
    "skills": [""],
    "projects": [{"title": "", "description": ""}],
    "achievements": [{"title": "", "description": ""}],
    "experience": [{"role": "", "company": "", "duration": "", "description": ""}],
}
```

The Flask integration saves generated PDFs in the instance data directory and serves the latest PDF through session-bound preview and download routes. Keep generated files and personal CV data out of Git. Define retention and cleanup rules before deploying with real CV data.

## Run the PDF generator test

The sample test generates a PDF for each template in the repository root. From the root directory run:

```bash
python -m tests.test_pdf
```

If `tests` is not configured as a Python package on your branch, use:

```bash
PYTHONPATH=. python tests/test_pdf.py
```

The resulting `*_cv.pdf` files are test artifacts: inspect them locally, but do not commit them.

## Project layout

```text
.
├── app.py
├── backend/
│   ├── cv_data.py
│   ├── cv_analyzer.py
│   └── pdf_generator.py
├── cv_templates/
│   ├── professional.py
│   ├── modern.py
│   ├── minimalist.py
│   └── ats_friendly.py
├── templates/
│   ├── index.html
│   ├── form.html
│   ├── suggestions.html
│   └── preview.html
├── static/
│   ├── css/
│   │   ├── home.css
│   │   ├── suggestions.css
│   │   └── preview.css
│   └── js/
│       └── validation.js
├── tests/
│   └── test_pdf.py
└── requirements.txt
```

Files may be absent on a branch where that member's work has not yet been merged.

## Team ownership (current plan)

- **Member 1:** CV input/data structure and the Flask application/routes.
- **Member 2:** CV analysis and suggestions.
- **Member 3:** PDF generator, CV layouts, template selection and preview/download integration.

Coordinate shared-file changes (especially `app.py`, `templates/form.html`, and `requirements.txt`) with the team before merging branches.
