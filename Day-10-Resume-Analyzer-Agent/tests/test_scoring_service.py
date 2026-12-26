
import pytest

from src.services.scoring_service import ResumeScoringService


@pytest.fixture
def scoring_service():
    return ResumeScoringService()


@pytest.fixture
def sample_resume():
    return {
        "name": "John Doe",
        "email": "john@example.com",
        "skills": [
            "Python", "SQL", "Django", "Machine Learning"
        ],
        "education": ["Bachelor"],
        "experience_keywords": ["developer", "engineer"],
        "certifications": ["certified"]
    }


def test_calculate_score_success(scoring_service, sample_resume):

    result = scoring_service.calculate_score(sample_resume)

    assert result["total_score"] > 0
    assert result["maximum_score"] == 100
    assert "breakdown" in result
    assert "strengths" in result
    assert "improvement_areas" in result


def test_score_never_exceeds_100(scoring_service, sample_resume):

    result = scoring_service.calculate_score(sample_resume)

    assert 0 <= result["total_score"] <= 100


def test_empty_resume_information(scoring_service):

    result = scoring_service.calculate_score({})

    assert result["total_score"] == 10
    assert result["matching_skills"] == []


def test_invalid_resume_information(scoring_service):

    with pytest.raises(ValueError, match="must be a dictionary"):
        scoring_service.calculate_score("invalid")


def test_invalid_extracted_fields(scoring_service):

    with pytest.raises(ValueError, match="must be lists"):
        scoring_service.calculate_score({
            "skills": "Python"
        })


def test_job_description_skill_matching(scoring_service):

    resume = {
        "skills": ["Python", "SQL"],
        "experience_keywords": [],
        "education": [],
        "certifications": []
    }

    result = scoring_service.calculate_score(
        resume,
        "We need a Python Django developer with SQL skills."
    )

    assert set(result["matching_skills"]) == {"Python", "SQL"}
    assert result["breakdown"]["skills"]["score"] == 27


def test_missing_certification_identified(scoring_service):

    resume = {
        "skills": ["Python"],
        "experience_keywords": ["developer"],
        "education": ["Bachelor"],
        "certifications": []
    }

    result = scoring_service.calculate_score(resume)

    assert any(
        "certifications" in area.lower()
        for area in result["improvement_areas"]
    )


def test_job_description_keywords(scoring_service):

    resume = {
        "skills": ["Python"],
        "experience_keywords": ["developer"],
        "education": ["Bachelor"],
        "certifications": ["certified"]
    }

    result = scoring_service.calculate_score(
        resume,
        "Python developer with experience in software development."
    )

    assert result["breakdown"]["keyword_relevance"]["score"] > 0
