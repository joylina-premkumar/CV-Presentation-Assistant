from io import BytesIO

import pytest
from pypdf import PdfReader

from backend.pdf_generator import generate_cv_pdf


@pytest.mark.parametrize("layout", ["professional", "modern", "minimalist", "ats_friendly"])
def test_each_layout_writes_a_readable_pdf(tmp_path, sample_cv, layout):
    output = tmp_path / f"{layout}.pdf"
    assert generate_cv_pdf(sample_cv, layout, str(output)) == str(output)
    assert output.read_bytes().startswith(b"%PDF-")

    reader = PdfReader(output)
    assert len(reader.pages) == 1
    text = reader.pages[0].extract_text()
    for value in (
        "Asha <Kumar> & Team", "asha@example.com", "B.Sc. Computer Science",
        "ABC College", "SQL", "CV Generator", "Python Intern", "Coding Competition",
    ):
        assert value in text


def test_default_layout_can_write_to_memory(sample_cv):
    output = BytesIO()
    assert generate_cv_pdf(sample_cv, output_path=output) is output
    output.seek(0)
    assert "Asha <Kumar> & Team" in PdfReader(output).pages[0].extract_text()


def test_modern_layout_paginates_and_preserves_all_entries(tmp_path, sample_cv):
    sample_cv["experience"] = [
        {
            "role": f"Placement {number:02d}",
            "company": "Example Studio",
            "duration": "2026",
            "description": "Developed a library application with the student team. " * 15,
        }
        for number in range(1, 16)
    ]
    output = tmp_path / "modern.pdf"
    generate_cv_pdf(sample_cv, "modern", str(output))

    reader = PdfReader(output)
    assert len(reader.pages) > 1
    text = "\n".join(page.extract_text() for page in reader.pages)
    for entry in sample_cv["experience"]:
        assert entry["role"] in text


def test_unknown_layout_does_not_create_output(tmp_path, sample_cv):
    output = tmp_path / "invalid.pdf"
    with pytest.raises(ValueError, match="Invalid template"):
        generate_cv_pdf(sample_cv, "unknown", str(output))
    assert not output.exists()


def test_file_write_failure_is_reported(tmp_path, sample_cv):
    output = tmp_path / "missing-directory" / "cv.pdf"
    with pytest.raises(RuntimeError, match="Could not generate the CV PDF") as error:
        generate_cv_pdf(sample_cv, output_path=str(output))
    assert isinstance(error.value.__cause__, OSError)
    assert not output.exists()
