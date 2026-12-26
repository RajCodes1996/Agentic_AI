
import re


class ResumeScoringService:

    SKILL_TARGET = 8
    EXPERIENCE_TARGET = 3

    STOP_WORDS = {
        "and", "the", "for", "with", "you", "your",
        "are", "our", "this", "that", "from", "will",
        "have", "has", "who", "what", "when", "where",
        "must", "should", "can", "able", "ability",
        "years", "year", "work", "working", "role",
        "job", "candidate", "looking", "required"
    }

    def calculate_score(self, extracted_info, job_description=None):

        if not isinstance(extracted_info, dict):
            raise ValueError("Extracted resume information must be a dictionary.")

        skills = extracted_info.get("skills") or []
        experience = extracted_info.get("experience_keywords") or []
        education = extracted_info.get("education") or []
        certifications = extracted_info.get("certifications") or []

        if not all(isinstance(items, list) for items in [
            skills, experience, education, certifications
        ]):
            raise ValueError("Extracted information fields must be lists.")

        job_description = (
            job_description.strip()
            if isinstance(job_description, str)
            else ""
        )

        job_skills = self._find_skills(job_description)

        if job_description and job_skills:
            matching_skills = [
                skill for skill in skills
                if skill.lower() in {item.lower() for item in job_skills}
            ]
            skills_score = round(
                40 * len(matching_skills) / len(job_skills)
            )
        else:
            matching_skills = skills
            skills_score = round(
                40 * min(len(skills) / self.SKILL_TARGET, 1)
            )

        experience_score = round(
            25 * min(len(experience) / self.EXPERIENCE_TARGET, 1)
        )

        education_score = 15 if education else 0
        certification_score = 10 if certifications else 0

        if job_description:
            keyword_score = self._calculate_keyword_score(
                extracted_info, job_description
            )
        else:
            # Neutral points because no job description was supplied.
            keyword_score = 10

        breakdown = {
            "skills": {
                "score": skills_score,
                "maximum": 40
            },
            "experience": {
                "score": experience_score,
                "maximum": 25
            },
            "education": {
                "score": education_score,
                "maximum": 15
            },
            "certifications": {
                "score": certification_score,
                "maximum": 10
            },
            "keyword_relevance": {
                "score": keyword_score,
                "maximum": 10
            }
        }

        total_score = sum(
            item["score"] for item in breakdown.values()
        )

        strengths = []
        improvement_areas = []

        if skills_score >= 25:
            strengths.append("Good skills coverage.")
        else:
            improvement_areas.append("Improve relevant technical skills.")

        if experience_score >= 17:
            strengths.append("Relevant experience keywords found.")
        else:
            improvement_areas.append("Add more relevant experience details.")

        if education_score:
            strengths.append("Education information is present.")
        else:
            improvement_areas.append("Add education qualifications.")

        if certification_score:
            strengths.append("Certifications are present.")
        else:
            improvement_areas.append("Add relevant certifications if available.")

        if job_description and keyword_score < 5:
            improvement_areas.append(
                "Improve alignment with job description keywords."
            )

        return {
            "total_score": total_score,
            "maximum_score": 100,
            "breakdown": breakdown,
            "matching_skills": matching_skills,
            "strengths": strengths,
            "improvement_areas": improvement_areas
        }

    @staticmethod
    def _find_skills(text):

        from src.services.information_extractor import InformationExtractor

        if not text:
            return []

        return [
            skill for skill in InformationExtractor.SKILLS
            if re.search(
                r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                text,
                re.IGNORECASE
            )
        ]

    def _calculate_keyword_score(self, extracted_info, job_description):

        resume_text = " ".join(
            str(value)
            for key, value in extracted_info.items()
            if key != "name"
        ).lower()

        job_words = {
            word for word in re.findall(r"\b[a-zA-Z]{3,}\b", job_description.lower())
            if word not in self.STOP_WORDS
        }

        if not job_words:
            return 0

        matched_words = {
            word for word in job_words
            if re.search(r"\b" + re.escape(word) + r"\b", resume_text)
        }

        return round(10 * len(matched_words) / len(job_words))
