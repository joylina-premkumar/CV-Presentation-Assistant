
from reportlab.platypus import (
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from xml.sax.saxutils import escape


def build_modern(cv):

    # -------------------------------------------------
    # COLORS
    # -------------------------------------------------

    dark_blue = colors.HexColor("#1E293B")
    light_blue = colors.HexColor("#CBD5E1")
    white = colors.white
    dark_text = colors.HexColor("#1F2937")
    grey_text = colors.HexColor("#64748B")

    # -------------------------------------------------
    # STYLES
    # -------------------------------------------------

    name_style = ParagraphStyle(
        "Name",
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=30,
        textColor=dark_blue,
        spaceAfter=8
    )

    summary_style = ParagraphStyle(
        "Summary",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=grey_text,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "Heading",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=dark_blue,
        spaceBefore=10,
        spaceAfter=6
    )

    normal_style = ParagraphStyle(
        "NormalText",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=dark_text,
        spaceAfter=4
    )

    left_heading_style = ParagraphStyle(
        "LeftHeading",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=white,
        spaceBefore=12,
        spaceAfter=7
    )

    left_text_style = ParagraphStyle(
        "LeftText",
        fontName="Helvetica",
        fontSize=8,
        leading=12,
        textColor=light_blue,
        spaceAfter=5
    )

    left_bold_style = ParagraphStyle(
        "LeftBold",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=white,
        spaceAfter=3
    )

    # -------------------------------------------------
    # GET CV DATA
    # -------------------------------------------------

    personal = cv.get("personal", {})

    name = personal.get("name", "")
    summary = personal.get("summary", "")

    # -------------------------------------------------
    # LEFT COLUMN
    # Contact, Skills, Education
    # -------------------------------------------------

    left_column = []

    # Contact details
    left_column.append(
        Paragraph("CONTACT", left_heading_style)
    )

    contact_fields = [
        ("Email", personal.get("email", "")),
        ("Phone", personal.get("phone", "")),
        ("Location", personal.get("location", "")),
        ("LinkedIn", personal.get("linkedin", "")),
        ("GitHub", personal.get("github", ""))
    ]

    for label, value in contact_fields:
        if value:
            left_column.append(
                Paragraph(
                    f"<b>{label}</b><br/>{escape(str(value))}",
                    left_text_style
                )
            )

    # Skills
    skills = cv.get("skills", [])

    if skills:
        left_column.append(
            Paragraph("SKILLS", left_heading_style)
        )

        for skill in skills:
            left_column.append(
                Paragraph(
                    f"• {escape(str(skill))}",
                    left_text_style
                )
            )

    # Education
    education = cv.get("education", [])

    if education:
        left_column.append(
            Paragraph("EDUCATION", left_heading_style)
        )

        for item in education:
            degree = escape(str(item.get("degree", "")))
            institution = escape(str(item.get("institution", "")))
            year = escape(str(item.get("year", "")))

            if degree:
                left_column.append(
                    Paragraph(degree, left_bold_style)
                )

            if institution:
                left_column.append(
                    Paragraph(institution, left_text_style)
                )

            if year:
                left_column.append(
                    Paragraph(year, left_text_style)
                )

            left_column.append(Spacer(1, 5))

    # -------------------------------------------------
    # RIGHT COLUMN
    # Name, Summary, Projects, Experience, Achievements
    # -------------------------------------------------

    right_column = []

    # Name
    if name:
        right_column.append(
            Paragraph(escape(str(name)), name_style)
        )

    # Professional summary
    if summary:
        right_column.append(
            Paragraph(escape(str(summary)), summary_style)
        )

    # Projects
    projects = cv.get("projects", [])

    if projects:
        right_column.append(
            Paragraph("PROJECTS", heading_style)
        )

        for project in projects:
            title = escape(str(project.get("title", "")))
            description = escape(str(project.get("description", "")))

            if title:
                right_column.append(
                    Paragraph(
                        f"<b>{title}</b>",
                        normal_style
                    )
                )

            if description:
                right_column.append(
                    Paragraph(description, normal_style)
                )

            right_column.append(Spacer(1, 6))

    # Experience
    experience = cv.get("experience", [])

    if experience:
        right_column.append(
            Paragraph("EXPERIENCE", heading_style)
        )

        for item in experience:
            role = escape(str(item.get("role", "")))
            company = escape(str(item.get("company", "")))
            duration = escape(str(item.get("duration", "")))
            description = escape(str(item.get("description", "")))

            if role:
                right_column.append(
                    Paragraph(
                        f"<b>{role}</b>",
                        normal_style
                    )
                )

            details = " | ".join(
                value for value in [company, duration] if value
            )

            if details:
                right_column.append(
                    Paragraph(details, normal_style)
                )

            if description:
                right_column.append(
                    Paragraph(description, normal_style)
                )

            right_column.append(Spacer(1, 6))

    # Achievements
    achievements = cv.get("achievements", [])

    if achievements:
        right_column.append(
            Paragraph("ACHIEVEMENTS", heading_style)
        )

        for item in achievements:
            title = escape(str(item.get("title", "")))
            description = escape(str(item.get("description", "")))

            if title:
                right_column.append(
                    Paragraph(
                        f"<b>{title}</b>",
                        normal_style
                    )
                )

            if description:
                right_column.append(
                    Paragraph(description, normal_style)
                )

            right_column.append(Spacer(1, 6))

    # -------------------------------------------------
    # CREATE TWO-COLUMN TABLE
    # -------------------------------------------------

    data = [
        [left_column, right_column]
    ]

    table = Table(
        data,
        colWidths=[160, 350],
        splitInRow=1,
        hAlign="LEFT"
    )

    table.setStyle(
        TableStyle([

            # Dark background for left column
            (
                "BACKGROUND",
                (0, 0),
                (0, 0),
                dark_blue
            ),

            # White background for right column
            (
                "BACKGROUND",
                (1, 0),
                (1, 0),
                white
            ),

            # Align content to the top
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),

            # Column padding
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                12
            ),

            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                12
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                15
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                15
            ),

        ])
    )

    return [table]
