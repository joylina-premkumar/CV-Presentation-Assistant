from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.pagesizes import A4

from cv_templates.professional import build_professional
from cv_templates.modern import build_modern
from cv_templates.minimalist import build_minimalist


def generate_cv_pdf(
    cv,
    template_name="professional",
    output_path="generated_cv.pdf"
):

    # 1. Select template
    # 2. Create PDF document
    # 3. Get content from selected template
    # 4. Build PDF
    # 5. Return output path

    pass