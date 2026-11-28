
from reportlab.platypus import (
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from xml.sax.saxutils import escape


def build_minimalist(cv):

    # -------------------------------------------------
    # COLORS
    # -------------------------------------------------

    black = colors.HexColor("#222222")
    dark_grey = colors.HexColor("#444444")
    grey = colors.HexColor("#777777")
    light_grey = colors.HexColor("#CCCCCC")

    # -------------------------------------------------
    # TEXT STYLES
    # -------------------------------------------------

    name_style = ParagraphStyle(
        "MinimalName",
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=30,
        textColor=black,
        spaceAfter=5
    )

    contact_style = ParagraphStyle(
        "MinimalContact",
        fontName="Helvetica",
        fontSize=8.5,
        leading=13,
        textColor=grey,
        spaceAfter=10
    )

    summary_style = ParagraphStyle(
        "MinimalSummary",
        fontName="Helvetica",
        fontSize=9.5,
        leading=15,
        textColor=dark_grey,
        spaceAfter=10
    )

    heading_style = ParagraphStyle(
        "MinimalHeading",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=black,
        spaceBefore=12,
        spaceAfter=5
    )

    subheading_style = ParagraphStyle(
        "MinimalSubheading",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=dark_grey,
        spaceAfter=2
    )

    normal_style = ParagraphStyle(
        "MinimalNormal",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=dark_grey,
        spaceAfter=4
    )

    # -------------------------------------------------
    # GET CV DATA
    # -------------------------------------------------

    personal = cv.get("personal", {})

    name = personal.get("name", "")
    email = personal.get("email", "")
    phone = personal.get("phone", "")
    location = personal.get("location", "")
    linkedin = personal.get("linkedin", "")
    github = personal.get("github", "")
    summary = personal.get("summary", "")

    content = []

    # -------------------------------------------------
    # NAME
    # -------------------------------------------------

    if name:
        content.append(
            Paragraph(escape(str(name)), name_style)
        )

    # -------------------------------------------------
    # CONTACT INFORMATION
    # -------------------------------------------------

    contact_details = [
        email,
        phone,
        location,
        linkedin,
        github
    ]

    contact_details = [
        escape(str(item))
        for item in contact_details
        if item
    ]

    if contact_details:
        contact_text = "  |  ".join(contact_details)

        content.append(
            Paragraph(contact_text, contact_style)
        )

    # Divider below personal details
    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=light_grey,
            spaceBefore=3,
            spaceAfter=8
        )
    )

    # -------------------------------------------------
    # PROFESSIONAL SUMMARY
    # -------------------------------------------------

    if summary:
        content.append(
            Paragraph("PROFILE", heading_style)
        )

        content.append(
            Paragraph(
                escape(str(summary)),
                summary_style
            )
        )

    # -------------------------------------------------
    # EDUCATION
    # -------------------------------------------------

    education = cv.get("education", [])

    if education:
        content.append(
            Paragraph("EDUCATION", heading_style)
        )

        for item in education:

            degree = escape(str(item.get("degree", "")))
            institution = escape(str(item.get("institution", "")))
            year = escape(str(item.get("year", "")))

            if degree:
                content.append(
                    Paragraph(degree, subheading_style)
                )

            details = " | ".join(
                value
                for value in [institution, year]
                if value
            )

            if details:
                content.append(
                    Paragraph(details, normal_style)
                )

            content.append(Spacer(1, 4))

    # -------------------------------------------------
    # SKILLS
    # -------------------------------------------------

    skills = cv.get("skills", [])

    if skills:
        content.append(
            Paragraph("SKILLS", heading_style)
        )

        skills_text = "  •  ".join(
            escape(str(skill))
            for skill in skills
            if skill
        )

        if skills_text:
            content.append(
                Paragraph(skills_text, normal_style)
            )

    # -------------------------------------------------
    # PROJECTS
    # -------------------------------------------------

    projects = cv.get("projects", [])

    if projects:
        content.append(
            Paragraph("PROJECTS", heading_style)
        )

        for project in projects:

            title = escape(str(project.get("title", "")))
            description = escape(
                str(project.get("description", ""))
            )

            if title:
                content.append(
                    Paragraph(title, subheading_style)
                )

            if description:
                content.append(
                    Paragraph(description, normal_style)
                )

            content.append(Spacer(1, 5))

    # -------------------------------------------------
    # EXPERIENCE
    # -------------------------------------------------

    experience = cv.get("experience", [])

    if experience:
        content.append(
            Paragraph("EXPERIENCE", heading_style)
        )

        for item in experience:

            role = escape(str(item.get("role", "")))
            company = escape(str(item.get("company", "")))
            duration = escape(str(item.get("duration", "")))
            description = escape(
                str(item.get("description", ""))
            )

            if role:
                content.append(
                    Paragraph(role, subheading_style)
                )

            details = " | ".join(
                value
                for value in [company, duration]
                if value
            )

            if details:
                content.append(
                    Paragraph(details, normal_style)
                )

            if description:
                content.append(
                    Paragraph(description, normal_style)
                )

            content.append(Spacer(1, 5))

    # -------------------------------------------------
    # ACHIEVEMENTS
    # -------------------------------------------------

    achievements = cv.get("achievements", [])

    if achievements:
        content.append(
            Paragraph("ACHIEVEMENTS", heading_style)
        )

        for item in achievements:

            title = escape(str(item.get("title", "")))
            description = escape(
                str(item.get("description", ""))
            )

            if title:
                content.append(
                    Paragraph(title, subheading_style)
                )

            if description:
                content.append(
                    Paragraph(description, normal_style)
                )

            content.append(Spacer(1, 5))

    # -------------------------------------------------
    # RETURN CONTENT TO PDF GENERATOR
    # -------------------------------------------------

    return content