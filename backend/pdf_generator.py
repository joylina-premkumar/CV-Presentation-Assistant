
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.pagesizes import A4

from cv_templates.professional import build_professional
from cv_templates.modern import build_modern
from cv_templates.minimalist import build_minimalist
from cv_templates.ats_friendly import build_ats_friendly


# -------------------------------------------------
# AVAILABLE CV TEMPLATES
# -------------------------------------------------

templates = {
    "professional": build_professional,
    "modern": build_modern,
    "minimalist": build_minimalist,
    "ats_friendly": build_ats_friendly
}


# -------------------------------------------------
# PDF GENERATION FUNCTION
# -------------------------------------------------

def generate_cv_pdf(
    cv,
    template_name="professional",
    output_path="generated_cv.pdf"
):

    # 1. Validate the selected template

    if template_name not in templates:
        raise ValueError(
            f"Invalid template: {template_name}. "
            f"Available templates: {', '.join(templates.keys())}"
        )

    # 2. Create the PDF document

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    # 3. Generate CV content using the selected template

    content = templates[template_name](cv)

    # 4. Build and save the PDF

    try:
        doc.build(content)

    except Exception as error:
        raise RuntimeError(
            f"Could not generate the CV PDF: {error}"
        ) from error

    # 5. Return the generated PDF path

    return output_path
