from reportlab.platypus import (
    Paragraph,
    Spacer,
    KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from xml.sax.saxutils import escape


def build_ats_friendly(cv):

    # -------------------------------------------------
    # COLORS: STRICTLY BLACK ON WHITE
    # -------------------------------------------------

    black = colors.black

    # -------------------------------------------------
    # TEXT STYLES
    # -------------------------------------------------

    name_style = ParagraphStyle(
        "ATSName",
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        alignment=TA_LEFT,
        textColor=black,
        spaceAfter=4
    )

    contact_style = ParagraphStyle(
        "ATSContact",
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        alignment=TA_LEFT,
        textColor=black,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "ATSHeading",
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        alignment=TA_LEFT,
        textColor=black,
        spaceBefore=12,
        spaceAfter=4,
        keepWithNext=True
    )

    subheading_style = ParagraphStyle(
        "ATSSubheading",
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        textColor=black,
        spaceAfter=2,
        keepWithNext=True
    )

    normal_style = ParagraphStyle(
        "ATSNormal",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        textColor=black,
        spaceAfter=4
    )

    # -------------------------------------------------
    # HELPER FUNCTION
    # -------------------------------------------------

    def add_section_heading(content, heading):
        content.append(
            Paragraph(
                escape(heading.upper()),
                heading_style
            )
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
            Paragraph(
                escape(str(name).strip()),
                name_style
            )
        )

    # -------------------------------------------------
    # CONTACT INFORMATION
    # -------------------------------------------------

    contact_details = [
        escape(str(item).strip())
        for item in [email, phone, location, linkedin, github]
        if item and str(item).strip()
    ]

    if contact_details:
        content.append(
            Paragraph(
                " | ".join(contact_details),
                contact_style
            )
        )

    # -------------------------------------------------
    # PROFESSIONAL SUMMARY
    # -------------------------------------------------

    if summary and str(summary).strip():
        add_section_heading(content, "Professional Summary")

        content.append(
            Paragraph(
                escape(str(summary).strip()),
                normal_style
            )
        )

    # -------------------------------------------------
    # EDUCATION
    # -------------------------------------------------

    education = cv.get("education", [])

    if education:
        add_section_heading(content, "Education")

        for item in education:
            degree = escape(str(item.get("degree", "")).strip())
            institution = escape(str(item.get("institution", "")).strip())
            year = escape(str(item.get("year", "")).strip())

            entry = []

            if degree:
                entry.append(Paragraph(degree, subheading_style))

            details = " | ".join(
                value for value in [institution, year] if value
            )

            if details:
                entry.append(Paragraph(details, normal_style))

            if entry:
                content.append(KeepTogether(entry))
                content.append(Spacer(1, 3))

    # -------------------------------------------------
    # SKILLS
    # -------------------------------------------------

    skills = cv.get("skills", [])

    if skills:
        valid_skills = [
            escape(str(skill).strip())
            for skill in skills
            if skill and str(skill).strip()
        ]

        if valid_skills:
            add_section_heading(content, "Skills")
            content.append(
                Paragraph(
                    ", ".join(valid_skills),
                    normal_style
                )
            )

    # -------------------------------------------------
    # EXPERIENCE
    # -------------------------------------------------

    experience = cv.get("experience", [])

    if experience:
        add_section_heading(content, "Experience")

        for item in experience:
            role = escape(str(item.get("role", "")).strip())
            company = escape(str(item.get("company", "")).strip())
            duration = escape(str(item.get("duration", "")).strip())
            description = escape(str(item.get("description", "")).strip())

            entry = []

            if role:
                entry.append(Paragraph(role, subheading_style))

            details = " | ".join(
                value for value in [company, duration] if value
            )

            if details:
                entry.append(Paragraph(details, normal_style))

            if description:
                entry.append(Paragraph(description, normal_style))

            if entry:
                content.append(KeepTogether(entry))
                content.append(Spacer(1, 4))

    # -------------------------------------------------
    # PROJECTS
    # -------------------------------------------------

    projects = cv.get("projects", [])

    if projects:
        add_section_heading(content, "Projects")

        for project in projects:
            title = escape(str(project.get("title", "")).strip())
            description = escape(str(project.get("description", "")).strip())

            entry = []

            if title:
                entry.append(Paragraph(title, subheading_style))

            if description:
                entry.append(Paragraph(description, normal_style))

            if entry:
                content.append(KeepTogether(entry))
                content.append(Spacer(1, 4))

    # -------------------------------------------------
    # ACHIEVEMENTS
    # -------------------------------------------------

    achievements = cv.get("achievements", [])

    if achievements:
        add_section_heading(content, "Achievements")

        for item in achievements:
            title = escape(str(item.get("title", "")).strip())
            description = escape(str(item.get("description", "")).strip())

            entry = []

            if title:
                entry.append(Paragraph(title, subheading_style))

            if description:
                entry.append(Paragraph(description, normal_style))

            if entry:
                content.append(KeepTogether(entry))
                content.append(Spacer(1, 4))

    # -------------------------------------------------
    # RETURN CONTENT TO PDF GENERATOR
    # -------------------------------------------------

    return content