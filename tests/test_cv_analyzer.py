import pytest

from backend.cv_analyzer import (
    analyze_cv,
    calculate_completeness_score,
    get_role_specific_suggestions,
    suggest_description_improvements,
)
from backend.cv_data import empty_cv


def test_empty_cv_has_zero_score_and_missing_sections():
    result = analyze_cv({})
    assert result["score"] == 0
    assert result["missing_sections"] == [
        "personal", "education", "skills", "projects", "achievements", "experience",
    ]


@pytest.mark.xfail(strict=True, reason="A personal dictionary with only empty values is treated as present")
def test_empty_cv_shape_reports_missing_personal_section():
    assert "personal" in analyze_cv(empty_cv())["missing_sections"]


def test_complete_cv_scores_100(sample_cv):
    result = analyze_cv(sample_cv)
    assert result["score"] == 100
    assert result["missing_sections"] == []
    assert result["incomplete_information"] == []


@pytest.mark.parametrize(("section", "points"), [
    ("personal", 20), ("education", 20), ("skills", 15),
    ("projects", 15), ("achievements", 10), ("experience", 20),
])
def test_complete_section_weights(sample_cv, section, points):
    assert calculate_completeness_score({section: sample_cv[section]}) == points


def test_partial_credit_averages_entries_before_rounding(sample_cv):
    complete = sample_cv["education"][0]
    cv = {
        "personal": {"name": "Asha Kumar", "email": "asha@example.com"},
        "education": [complete, {**complete, "year": ""}],
        "skills": ["  "],
        "projects": [{"title": "Library Tracker"}],
    }
    # Personal 13⅓, education 16⅔, and project 7.5 round to 38 in total.
    result = analyze_cv(cv)
    assert result["score"] == 38
    assert result["incomplete_information"] == [
        "Personal information: phone is missing.",
        "Personal information: linkedin is missing.",
        "Education entry 2: year is missing.",
        "Project 1: description is missing.",
        "Skill 1: Skill name is empty.",
    ]


@pytest.mark.parametrize("section", ["projects", "experience"])
@pytest.mark.parametrize(("word_count", "should_suggest"), [(0, True), (9, True), (10, False)])
def test_description_suggestion_threshold(section, word_count, should_suggest):
    cv = {
        "personal": {"summary": "I build Python tools for student teams and school libraries"},
        section: [{"description": " ".join(["sample"] * word_count)}],
    }
    assert bool(suggest_description_improvements(cv)) is should_suggest


@pytest.mark.parametrize(("summary", "expected_feedback"), [
    (" \t ", "Professional summary: Add a short introduction"),
    ("... -- !!!", "Professional summary: Add a short introduction"),
    ("I am a dev", "Professional summary: Add more detail"),
    (
        "I build Python tools for student teams and libraries",
        "Professional summary: Add more detail",
    ),
    (
        "I am a RESULTS-DRIVEN developer who is ready to take on challenges",
        "Professional summary: Back up “results driven”",
    ),
    ("I build Python tools for student teams and school libraries", None),
])
def test_professional_summary_feedback(summary, expected_feedback):
    suggestions = analyze_cv({"personal": {"summary": summary}}, "Data Analyst")[
        "description_suggestions"
    ]
    if expected_feedback is None:
        assert suggestions == []
    else:
        assert len(suggestions) == 1
        assert suggestions[0].startswith(expected_feedback)
        assert "Data Analyst" in suggestions[0]
        assert "Which skills or tools did you use?" in suggestions[0]
        assert "Who benefited, or what changed?" in suggestions[0]


def test_role_suggestions_match_skills_without_case_or_spacing():
    result = get_role_specific_suggestions({"skills": [" python ", "sQl"]}, " Data Analyst ")
    assert result["selected_role"] == "Data Analyst"
    assert result["missing_recommended_skills"] == ["Excel", "Power BI", "Tableau", "Statistics"]


def test_unknown_role_returns_no_recommended_skills():
    result = get_role_specific_suggestions({"skills": ["Python"]}, "Archivist")
    assert result["selected_role"] == "Archivist"
    assert result["recommended_skills"] == []
    assert result["missing_recommended_skills"] == []
