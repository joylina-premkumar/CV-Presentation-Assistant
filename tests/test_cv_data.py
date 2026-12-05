import pytest
from werkzeug.datastructures import MultiDict

from backend.cv_data import build_cv, empty_cv


def test_empty_cv_has_independent_fields_and_lists():
    first = empty_cv()
    first["personal"]["name"] = "Sample Applicant"
    first["skills"].append("Python")
    second = empty_cv()
    assert second["personal"]["name"] == ""
    assert second["skills"] == []


def test_minimal_submission_trims_fields_and_ignores_blank_rows():
    cv, errors = build_cv(MultiDict({
        "name": "  Asha Kumar ",
        "email": " asha@example.com ",
        "skills": ["  ", " Python ", "", "SQL"],
        "project_title": " ",
        "project_description": "",
    }))
    assert errors == []
    assert cv["personal"]["name"] == "Asha Kumar"
    assert cv["personal"]["email"] == "asha@example.com"
    assert cv["personal"]["phone"] == ""
    assert cv["skills"] == ["Python", "SQL"]
    assert cv["projects"] == []


def test_blank_required_fields_are_reported_together():
    _, errors = build_cv(MultiDict({"name": " ", "email": "\t"}))
    assert errors == ["Full name is required.", "Email address is required."]


@pytest.mark.parametrize("email", ["missing-at", "asha@example", "asha name@example.com", "a@@example.com"])
def test_invalid_email(email):
    _, errors = build_cv(MultiDict({"name": "Asha Kumar", "email": email}))
    assert errors == ["Enter a valid email address."]


@pytest.mark.parametrize(("phone", "valid"), [
    ("", True),
    ("123456", False),
    ("1234567", True),
    ("1" * 20, True),
    ("1" * 21, False),
    ("+91 (555) 012-3456", True),
    ("phone123", False),
])
def test_optional_phone_validation_and_length_boundaries(phone, valid):
    _, errors = build_cv(MultiDict({
        "name": "Asha Kumar", "email": "asha@example.com", "phone": phone,
    }))
    assert errors == ([] if valid else ["Enter a valid phone number."])


@pytest.mark.xfail(strict=True, reason="Phone validation accepts formatting characters without digits")
def test_phone_must_contain_digits():
    _, errors = build_cv(MultiDict({
        "name": "Asha Kumar", "email": "asha@example.com", "phone": "-------",
    }))
    assert errors == ["Enter a valid phone number."]


def test_repeated_rows_keep_order_and_flag_missing_cells():
    cv, errors = build_cv(MultiDict({
        "name": "Asha Kumar",
        "email": "asha@example.com",
        "education_degree": [" Diploma ", " Degree "],
        "education_institution": [" Example School ", "Example College"],
        "education_year": ["2024"],
        "project_title": "Library Tracker",
        "achievement_title": "Coding Competition",
        "experience_role": "Intern",
        "experience_company": "Example Studio",
        "experience_duration": "2025",
    }))
    assert cv["education"] == [
        {"degree": "Diploma", "institution": "Example School", "year": "2024"},
        {"degree": "Degree", "institution": "Example College", "year": ""},
    ]
    assert errors == [
        "Please complete all fields in education, entry 2.",
        "Please complete all fields in projects, entry 1.",
        "Please complete all fields in achievements, entry 1.",
        "Please complete all fields in experience, entry 1.",
    ]
