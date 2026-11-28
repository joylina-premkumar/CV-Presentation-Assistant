from reportlab.platypus import (
    Paragraph,
    Spacer,
    HRFlowable
)

from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.lib import colors


def build_professional(cv):

    styles = getSampleStyleSheet()
    
    navy = colors.HexColor("#1E40AF")

    styles["Title"].textColor = navy
    styles["Heading2"].textColor = navy
    styles["Heading3"].textColor = navy

    content = []

    personal = cv.get("personal", {})

    # NAME
    name = personal.get("name", "")

    content.append(
        Paragraph(name, styles["Title"])
    )

    # SUMMARY
    summary = personal.get("summary", "")

    if summary:
        content.append(Spacer(1, 8))

        content.append(
            Paragraph(summary, styles["Normal"])
        )

    # CONTACT INFORMATION
    contact = [
        personal.get("email", ""),
        personal.get("phone", ""),
        personal.get("location", ""),
        personal.get("linkedin", ""),
        personal.get("github", "")
    ]

    contact = [item for item in contact if item]

    if contact:
        content.append(Spacer(1, 8))

        content.append(
            Paragraph(" | ".join(contact), styles["Normal"])
        )

    # EDUCATION
    education = cv.get("education", [])

    if education:
        content.append(Spacer(1, 15))

        content.append(
            Paragraph("EDUCATION", styles["Heading2"])
        )

        content.append(
            HRFlowable(width="100%")
        )

        for item in education:
            content.append(
                Paragraph(
                    item.get("degree", ""),
                    styles["Heading3"]
                )
            )

            content.append(
                Paragraph(
                    item.get("institution", ""),
                    styles["Normal"]
                )
            )

            content.append(
                Paragraph(
                    item.get("year", ""),
                    styles["Normal"]
                )
            )

            content.append(Spacer(1, 8))
            
    #SKILLS
    skills = cv.get("skills", [])

    if skills:
        content.append(
            Paragraph("SKILLS", styles["Heading2"])
        )

        content.append(
            Paragraph(
                " • ".join(skills),
                styles["Normal"]
            )
        )
        
    #PROJECTS
    projects = cv.get("projects", [])

    if projects:
        content.append(
            Paragraph("PROJECTS", styles["Heading2"])
        )

        for project in projects:
            content.append(
                Paragraph(
                    project.get("title", ""),
                    styles["Heading3"]
                )
            )

            content.append(
                Paragraph(
                    project.get("description", ""),
                    styles["Normal"]
                )
            )

            content.append(Spacer(1, 8))
            
    # EXPERIENCE
    experience = cv.get("experience", [])
    
    if experience:
        content.append(Spacer(1, 15))
        
        content.append(Paragraph("EXPERIENCE", styles["Heading2"]))
        
        content.append(HRFlowable(width="100%"))

        for item in experience:
            role = item.get("role", "")
            
            company = item.get("company", "")
            
            duration = item.get("duration", "")
            
            description = item.get("description", "")

            header_parts = [part for part in [role, company] if part]
            
            if header_parts:
                content.append(Paragraph(" - ".join(header_parts), styles["Heading3"]))
            
            if duration:
                content.append(Paragraph(duration, styles["Normal"]))
            
            if description:
                content.append(Paragraph(description, styles["Normal"]))

            content.append(Spacer(1, 8))

    # ACHIEVEMENTS
    achievements = cv.get("achievements", [])
    
    if achievements:
        content.append(Spacer(1, 15))
        
        content.append(Paragraph("ACHIEVEMENTS", styles["Heading2"]))
        
        content.append(HRFlowable(width="100%"))

        for achievement in achievements:
            title = achievement.get("title", "")
        
            description = achievement.get("description", "")

            if title:
                content.append(Paragraph(title, styles["Heading3"]))
        
            if description:
                content.append(Paragraph(description, styles["Normal"]))

            content.append(Spacer(1, 8))
            
    

    return content