
import re


class InformationExtractor:

    SKILLS = [
        "Python", "Java", "C++", "JavaScript", "TypeScript",
        "SQL", "HTML", "CSS", "React", "Node.js",
        "Django", "Flask", "FastAPI", "Streamlit",
        "Machine Learning", "Deep Learning",
        "Artificial Intelligence", "NLP",
        "TensorFlow", "PyTorch", "Scikit-learn",
        "Pandas", "NumPy", "Matplotlib",
        "Power BI", "Tableau", "Excel",
        "AWS", "Azure", "Docker", "Git",
        "MongoDB", "PostgreSQL", "MySQL"
    ]

    EDUCATION_KEYWORDS = [
        "Bachelor", "Master", "B.Tech", "M.Tech",
        "B.E.", "M.E.", "B.Sc", "M.Sc",
        "BCA", "MCA", "MBA", "PhD",
        "Diploma", "High School", "Intermediate"
    ]

    EXPERIENCE_KEYWORDS = [
        "intern", "developer", "engineer",
        "manager", "analyst", "consultant",
        "designer", "architect", "lead"
    ]

    CERTIFICATION_KEYWORDS = [
        "certification", "certified",
        "certificate", "course completion"
    ]

    def extract(self, text):

        if not text or not isinstance(text, str):
            raise ValueError("Resume text cannot be empty.")

        email_match = re.search(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            text
        )

        phone_match = re.search(
            r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?(?:\d{10})(?!\w)",
            text
        )

        skills = [
            skill for skill in self.SKILLS
            if re.search(
                r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                text,
                re.IGNORECASE
            )
        ]

        education = [
            keyword for keyword in self.EDUCATION_KEYWORDS
            if re.search(re.escape(keyword), text, re.IGNORECASE)
        ]

        experience = [
            keyword for keyword in self.EXPERIENCE_KEYWORDS
            if re.search(re.escape(keyword), text, re.IGNORECASE)
        ]

        certifications = [
            keyword for keyword in self.CERTIFICATION_KEYWORDS
            if re.search(re.escape(keyword), text, re.IGNORECASE)
        ]

        lines = [line.strip() for line in text.splitlines() if line.strip()]

        name = lines[0] if lines else None

        return {
            "name": name,
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0) if phone_match else None,
            "skills": skills,
            "education": education,
            "experience_keywords": experience,
            "certifications": certifications
        }
