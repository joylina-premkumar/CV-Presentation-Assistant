
"""
CV Analyzer
Module for analyzing CV completeness
and generating improvement suggestions.
"""

import re


DEFAULT_TARGET_ROLE = "Python Developer"
MIN_DESCRIPTION_WORDS = 10
SUMMARY_CLICHES = (
    "team player",
    "quick learner",
    "hard worker",
    "hardworking individual",
    "results driven",
    "self motivated individual",
)
ROLE_SKILLS = {
    "Python Developer": [
        "Python", "SQL", "Django", "Flask", "Git", "REST API"
    ],

    "Web Developer": [
        "HTML", "CSS", "JavaScript", "Bootstrap", "React", "Git"
    ],

    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI", "Tableau", "Statistics"
    ],

    "Software Engineer": [
        "Python", "Java", "Data Structures",
        "Algorithms", "Git", "SQL"
    ],

    "UI/UX Designer": [
        "Figma", "Adobe XD", "Wireframing",
        "Prototyping", "User Research"
    ]
}


def identify_missing_sections(cv):
    """
    Identify CV sections that are empty or missing.
    """

    missing_sections = []

    sections = [
        "personal",
        "education",
        "skills",
        "projects",
        "achievements",
        "experience"
    ]

    for section in sections:
        if not cv.get(section):
            missing_sections.append(section)

    return missing_sections

def find_incomplete_information(cv):
    """
    Find CV entries that have missing or blank fields.
    """

    incomplete = []

    # Check personal information
    personal_fields = ["name", "email", "phone", "linkedin"]

    for field in personal_fields:
        if not cv.get("personal", {}).get(field):
            incomplete.append(f"Personal information: {field} is missing.")

    # Check education information
    for index, education in enumerate(cv.get("education", [])):
        for field in ["degree", "institution", "year"]:
            if not education.get(field):
                incomplete.append(
                    f"Education entry {index + 1}: {field} is missing."
                )

    # Check projects
    for index, project in enumerate(cv.get("projects", [])):
        for field in ["title", "description"]:
            if not project.get(field):
                incomplete.append(
                    f"Project {index + 1}: {field} is missing."
                )

    # Check achievements
    for index, achievement in enumerate(cv.get("achievements", [])):
        for field in ["title", "description"]:
            if not achievement.get(field):
                incomplete.append(
                    f"Achievement {index + 1}: {field} is missing."
                )

    # Check experience
    for index, experience in enumerate(cv.get("experience", [])):
        for field in ["role", "company", "duration", "description"]:
            if not experience.get(field):
                incomplete.append(
                    f"Experience {index + 1}: {field} is missing."
                )

    # Check skills
    for index, skill in enumerate(cv.get("skills", [])):
        if not skill.strip():
            incomplete.append(
                f"Skill {index + 1}: Skill name is empty."
            )

    return incomplete

def calculate_completeness_score(cv):
    """
    Calculate CV completeness score out of 100.
    """

    score = 0

    # Helper function to calculate completed fields
    def completion_ratio(data, fields):
        if not data:
            return 0

        completed = sum(
            1 for field in fields if data.get(field)
        )

        return completed / len(fields)

    # 1. Personal Information (20 marks)
    personal = cv.get("personal", {})
    score += 20 * completion_ratio(
        personal, ["name", "email", "phone"]
    )

    # 2. Education (20 marks)
    education = cv.get("education", [])
    if education:
        total = sum(
            completion_ratio(entry, ["degree", "institution", "year"])
            for entry in education
        )
        score += 20 * total / len(education)

    # 3. Skills (15 marks)
    skills = cv.get("skills", [])
    if any(skill.strip() for skill in skills if isinstance(skill, str)):
        score += 15

    # 4. Projects (15 marks)
    projects = cv.get("projects", [])
    if projects:
        total = sum(
            completion_ratio(entry, ["title", "description"])
            for entry in projects
        )
        score += 15 * total / len(projects)

    # 5. Achievements (10 marks)
    achievements = cv.get("achievements", [])
    if achievements:
        total = sum(
            completion_ratio(entry, ["title", "description"])
            for entry in achievements
        )
        score += 10 * total / len(achievements)

    # 6. Experience (20 marks)
    experience = cv.get("experience", [])
    if experience:
        total = sum(
            completion_ratio(
                entry, ["role", "company", "duration", "description"]
            )
            for entry in experience
        )
        score += 20 * total / len(experience)

    return round(score)


def suggest_description_improvements(cv, target_role=DEFAULT_TARGET_ROLE):
    suggestions = []

    summary = cv.get("personal", {}).get("summary", "")
    words = re.findall(r"\w+", summary.casefold())
    role = target_role.strip()
    role_label = f"the {role} role" if role in ROLE_SKILLS else "your target role"
    detail_prompts = (
        "What did you build, analyze, design, or improve? "
        "Which skills or tools did you use? Who benefited, or what changed?"
    )

    if not words:
        suggestions.append(
            f"Professional summary: Add a short introduction for {role_label}. "
            f"Pick one project or experience to describe. {detail_prompts}"
        )
    elif len(words) < MIN_DESCRIPTION_WORDS:
        suggestions.append(
            f"Professional summary: Add more detail relevant to {role_label}. {detail_prompts}"
        )
    else:
        normalized_summary = f" {' '.join(words)} "
        cliche = next(
            (phrase for phrase in SUMMARY_CLICHES if f" {phrase} " in normalized_summary),
            None,
        )
        if cliche:
            suggestions.append(
                f"Professional summary: Back up “{cliche}” with a real example relevant "
                f"to {role_label}. {detail_prompts}"
            )

    # Check project descriptions
    for index, project in enumerate(cv.get("projects", [])):
        description = project.get("description", "").strip()

        if not description:
            suggestions.append(
                f"Project {index + 1}: Add a description explaining "
                "what you built, which tools you used, and its purpose."
            )
        elif len(description.split()) < MIN_DESCRIPTION_WORDS:
            suggestions.append(
                f"Project {index + 1}: Expand your description. "
                "Explain your contribution, tools used, and outcome."
            )

    # Check achievement descriptions
    for index, achievement in enumerate(cv.get("achievements", [])):
        description = achievement.get("description", "").strip()

        if not description:
            suggestions.append(
                f"Achievement {index + 1}: Explain what you achieved "
                "and why it is important."
            )

    # Check experience descriptions
    for index, experience in enumerate(cv.get("experience", [])):
        description = experience.get("description", "").strip()

        if not description:
            suggestions.append(
                f"Experience {index + 1}: Describe your responsibilities "
                "and contributions."
            )
        elif len(description.split()) < MIN_DESCRIPTION_WORDS:
            suggestions.append(
                f"Experience {index + 1}: Add more detail about your "
                "responsibilities, tools, and results."
            )

    return suggestions

def get_role_specific_suggestions(cv, target_role=DEFAULT_TARGET_ROLE):

    role_suggestions = {
        "Python Developer":
            "Highlight Python projects, programming skills, "
            "database knowledge, and problem-solving experience.",

        "Web Developer":
            "Highlight websites you developed, frontend skills, "
            "backend knowledge, and responsive design.",

        "Data Analyst":
            "Highlight data analysis projects, visualisation skills, "
            "statistical knowledge, and tools you have used.",

        "Software Engineer":
            "Highlight software projects, programming languages, "
            "data structures, algorithms, and teamwork.",

        "UI/UX Designer":
            "Highlight your design projects, wireframes, prototypes, "
            "user research, and design tools."
    }

    selected_role = target_role.strip()

    if selected_role not in ROLE_SKILLS:
        return {
            "selected_role": selected_role,
            "recommended_skills": [],
            "missing_recommended_skills": [],
            "role_suggestions": "No predefined suggestions available for this role."
        }

    current_skills = [
        skill.strip().lower()
        for skill in cv.get("skills", [])
        if isinstance(skill, str)
    ]

    recommended_skills = ROLE_SKILLS[selected_role]

    missing_skills = [
        skill for skill in recommended_skills
        if skill.lower() not in current_skills
    ]

    return {
        "selected_role": selected_role,
        "recommended_skills": recommended_skills,
        "missing_recommended_skills": missing_skills,
        "role_suggestions": role_suggestions[selected_role]
    }



def analyze_cv(cv, target_role=DEFAULT_TARGET_ROLE):

    # 1. Identify missing CV sections
    missing_sections = identify_missing_sections(cv)

    # 2. Find incomplete information
    incomplete_information = find_incomplete_information(cv)

    # 3. Calculate CV completeness score
    score = calculate_completeness_score(cv)

    # 4. Generate description improvement suggestions
    description_suggestions = suggest_description_improvements(cv, target_role)

    # 5. Generate role-specific suggestions
    role_result = get_role_specific_suggestions(cv, target_role)

    # Combine all results into one dictionary
    result = {
        "score": score,
        "missing_sections": missing_sections,
        "incomplete_information": incomplete_information,
        "description_suggestions": description_suggestions,
        "selected_role": role_result["selected_role"],
        "recommended_skills": role_result["recommended_skills"],
        "missing_recommended_skills": role_result["missing_recommended_skills"],
        "role_suggestions": role_result["role_suggestions"]
    }

    return result



if __name__ == "__main__":

    # Sample CV for testing
    sample_cv = {
        "personal": {
            "name": "Asha",
            "email": "asha@gmail.com",
            "phone": "9876543210"
        },

        "education": [
            {
                "degree": "B.Tech IT",
                "institution": "SNUC",
                "year": "2029"
            }
        ],

        "skills": ["Python", "HTML"],

        "projects": [
            {
                "title": "CV Builder",
                "description": ""
            }
        ],

        "achievements": [],

        "experience": []
    }

    # TEST 1: Identify missing CV sections
    missing = identify_missing_sections(sample_cv)

    print("\n--- MISSING CV SECTIONS ---")
    print(missing)

    # TEST 2: Identify incomplete information
    incomplete = find_incomplete_information(sample_cv)

    print("\n--- INCOMPLETE INFORMATION ---")
    for item in incomplete:
        print(item)

    # TEST 3: Calculate CV completeness score
    score = calculate_completeness_score(sample_cv)

    print("\n--- CV COMPLETENESS SCORE ---")
    print(f"Your CV Score: {score}/100")

    # TEST 4: Suggest description improvements
    improvements = suggest_description_improvements(sample_cv)

    print("\n--- DESCRIPTION IMPROVEMENTS ---")
    for item in improvements:
        print(item)

    # TEST 5: Role-specific suggestions
    role_result = get_role_specific_suggestions(
        sample_cv, "Python Developer"
    )

    print("\n--- ROLE-SPECIFIC SUGGESTIONS ---")
    print("Selected Role:", role_result["selected_role"])

    print("\nRecommended Skills:")
    print(role_result["recommended_skills"])

    print("\nSkills You Can Consider Learning:")
    print(role_result["missing_recommended_skills"])

    print("\nRole Improvement Suggestions:")
    print(role_result["role_suggestions"])

    # TEST 6: Test the main analyze_cv() function
    final_result = analyze_cv(
        sample_cv,
        target_role="Python Developer"
    )

    print("\n========== FINAL CV ANALYSIS ==========")

    for key, value in final_result.items():
        print(f"\n{key}: {value}")

    print("\n========== ANALYSIS COMPLETED ==========")



