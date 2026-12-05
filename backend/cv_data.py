
import re


def empty_cv():
    """Return an empty CV with the standard project structure."""

    return {
        "personal": {
            "name": "",
            "email": "",
            "phone": "",
            "location": "",
            "linkedin": "",
            "github": "",
            "summary": ""
        },
        "education": [],
        "skills": [],
        "projects": [],
        "achievements": [],
        "experience": []
    }


def build_cv(form):
    """
    Process submitted form data.

    Returns:
        (cv, errors)
    """

    cv = empty_cv()
    errors = []

    def get_value(key):
        return form.get(key, "").strip()

    def get_entries(prefix, fields):
        """Convert repeated form fields into a list of dictionaries."""

        entries = []
        values = [form.getlist(prefix + "_" + field) for field in fields]

        if not values:
            return entries

        count = max((len(v) for v in values), default=0)

        for i in range(count):
            entry = {}

            for field, field_values in zip(fields, values):
                value = field_values[i].strip() if i < len(field_values) else ""
                entry[field] = value

            # Ignore completely empty rows
            if any(entry.values()):
                entries.append(entry)

        return entries

    # ---------------- PERSONAL DETAILS ----------------

    name = get_value("name")
    email = get_value("email")
    phone = get_value("phone")

    if not name:
        errors.append("Full name is required.")

    if not email:
        errors.append("Email address is required.")
    elif not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        errors.append("Enter a valid email address.")

    if not phone:
        errors.append("Phone number is required.")
    elif not re.fullmatch(r"[0-9+\-\s()]{7,20}", phone):
        errors.append("Enter a valid phone number.")

    cv["personal"] = {
        "name": name,
        "email": email,
        "phone": phone,
        "location": get_value("location"),
        "linkedin": get_value("linkedin"),
        "github": get_value("github"),
        "summary": get_value("summary")
    }

    # ---------------- EDUCATION ----------------

    cv["education"] = get_entries(
        "education",
        ["degree", "institution", "year"]
    )

    if not cv["education"]:
        errors.append("At least one education entry is required.")

    # ---------------- SKILLS ----------------

    skills = form.getlist("skills")

    cv["skills"] = [
        skill.strip()
        for skill in skills
        if skill.strip()
    ]

    # ---------------- PROJECTS ----------------

    cv["projects"] = get_entries(
        "project",
        ["title", "description"]
    )

    # ---------------- ACHIEVEMENTS ----------------

    cv["achievements"] = get_entries(
        "achievement",
        ["title", "description"]
    )

    # ---------------- EXPERIENCE ----------------

    cv["experience"] = get_entries(
        "experience",
        ["role", "company", "duration", "description"]
    )

    # Check incomplete entries
    for section in ["education", "projects", "achievements", "experience"]:
        for index, entry in enumerate(cv[section], start=1):
            if not all(entry.values()):
                errors.append(
                    f"Please complete all fields in {section}, entry {index}."
                )

    return cv, errors
