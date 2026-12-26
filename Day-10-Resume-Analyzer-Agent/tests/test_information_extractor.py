
import pytest

from src.services.information_extractor import InformationExtractor


@pytest.fixture
def extractor():
    return InformationExtractor()


def test_extract_complete_resume(extractor):

    text = """
    John Doe
    john.doe@gmail.com
    +919876543210

    Python Developer
    Skills: Python, Machine Learning, SQL, Django

    Education: B.Tech Computer Science

    Experience: Software Developer Intern

    Certifications: AWS Certified Developer
    """

    result = extractor.extract(text)

    assert result["name"] == "John Doe"
    assert result["email"] == "john.doe@gmail.com"
    assert result["phone"] == "+919876543210"
    assert "Python" in result["skills"]
    assert "Machine Learning" in result["skills"]
    assert "SQL" in result["skills"]
    assert "B.Tech" in result["education"]
    assert "developer" in result["experience_keywords"]
    assert "certified" in result["certifications"]


def test_extract_email(extractor):

    result = extractor.extract(
        "John Doe\njohn@example.com"
    )

    assert result["email"] == "john@example.com"


def test_extract_phone(extractor):

    result = extractor.extract(
        "John Doe\n9876543210"
    )

    assert result["phone"] == "9876543210"


def test_extract_skills(extractor):

    result = extractor.extract(
        "Python, Java, TensorFlow and Docker"
    )

    assert "Python" in result["skills"]
    assert "Java" in result["skills"]
    assert "TensorFlow" in result["skills"]
    assert "Docker" in result["skills"]


def test_extract_missing_information(extractor):

    result = extractor.extract("John Doe")

    assert result["name"] == "John Doe"
    assert result["email"] is None
    assert result["phone"] is None
    assert result["skills"] == []


def test_extract_empty_text(extractor):

    with pytest.raises(ValueError, match="Resume text cannot be empty"):
        extractor.extract("")


def test_extract_none(extractor):

    with pytest.raises(ValueError, match="Resume text cannot be empty"):
        extractor.extract(None)
