from backend.pdf_generator import generate_cv_pdf

# Replace this with a sample CV dictionary
sample_cv = {
    "personal": {
        "name": "Asha Kumar",
        "email": "asha@example.com",
        "phone": "9876543210",
        "location": "Chennai",
        "linkedin": "linkedin.com/in/asha",
        "github": "github.com/asha",
        "summary": "Computer Science student interested in Python development."
    },
    "education": [
        {
            "degree": "B.Sc. Computer Science",
            "institution": "ABC College",
            "year": "2026"
        }
    ],
    "skills": ["Python", "SQL", "HTML", "CSS"],
    "projects": [
        {
            "title": "CV Generator",
            "description": "Developed a Python-based CV generation application."
        }
    ],
    "experience": [
        {
            "role": "Python Intern",
            "company": "XYZ Company",
            "duration": "2025",
            "description": "Worked on Python programming tasks."
        }
    ],
    "achievements": [
        {
            "title": "Coding Competition",
            "description": "Participated in a college coding competition."
        }
    ]
}

# Generate all four PDFs

for template in [
    "professional",
    "modern",
    "minimalist",
    "ats_friendly"
]:

    filename = f"{template}_cv.pdf"

    generate_cv_pdf(
        sample_cv,
        template_name=template,
        output_path=filename
    )

    print(f"Generated: {filename}")