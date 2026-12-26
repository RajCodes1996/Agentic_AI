# AI Resume Analyzer Agent

An AI-powered Resume Analyzer built with Python, Streamlit, and Large Language Models (LLMs). It extracts information from PDF resumes, evaluates candidate profiles, calculates a resume score, and generates actionable recommendations using Groq or Ollama.

## Features

- **PDF Resume Parsing:** Extracts text from uploaded PDF resumes using PyMuPDF.
- **Text Cleaning:** Normalizes extracted text and removes unwanted characters.
- **Information Extraction:** Identifies candidate details, email, phone number, technical skills, education, experience keywords, and certifications.
- **AI-Powered Analysis:** Generates resume summaries, strengths, weaknesses, and improvement recommendations.
- **Resume Scoring:** Calculates a transparent score out of 100 using rule-based criteria.
- **Job Description Matching:** Evaluates skill and keyword relevance against a supplied job description.
- **Hybrid LLM Support:** Supports Groq cloud inference and Ollama local inference.
- **Interactive Interface:** Provides a Streamlit dashboard for uploading and analyzing resumes.

## Technology Stack

- Python
- Streamlit
- PyMuPDF
- Groq API
- Ollama
- Requests
- Python-dotenv
- Pytest

## Project Architecture

```text
Day-10-Resume-Analyzer-Agent/
│
├── src/
│   ├── llm/
│   │   └── llm_client.py
│   │
│   ├── services/
│   │   ├── resume_parser.py
│   │   ├── information_extractor.py
│   │   ├── resume_analyzer.py
│   │   └── scoring_service.py
│   │
│   └── utils/
│       └── text_cleaner.py
│
├── tests/
│   ├── test_resume_parser.py
│   ├── test_text_cleaner.py
│   ├── test_information_extractor.py
│   ├── test_llm_client.py
│   ├── test_resume_analyzer.py
│   └── test_scoring_service.py
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Day-10-Resume-Analyzer-Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
LLM_PROVIDER=groq

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

For Groq, obtain an API key from [Groq Console](https://console.groq.com/).

For Ollama, install [Ollama](https://ollama.com/) and download the model:

```bash
ollama pull qwen2.5:0.5b
```

Keep your actual API key private. Never commit your `.env` file to GitHub.

## Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

## How It Works

1. Upload a PDF resume.
2. Select Groq or Ollama as the LLM provider.
3. Optionally provide a job description.
4. Extract and clean resume text.
5. Identify candidate information and technical skills.
6. Calculate the resume score.
7. Generate AI-powered resume analysis.
8. View strengths, weaknesses, matching skills, and recommendations.

## Resume Scoring Criteria

The scoring service uses the following weighted criteria:

| Criterion | Maximum Score |
|---|---:|
| Skills relevance | 40 |
| Experience | 25 |
| Education | 15 |
| Certifications | 10 |
| Keyword relevance | 10 |
| **Total** | **100** |

Scores are heuristic estimates based on extracted information and should not be treated as objective measures of candidate quality.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

### Latest Test Results

**39 tests passed, 1 warning.**

The test suite covers PDF parsing, text cleaning, information extraction, LLM client behavior, resume analysis, and scoring functionality.

## Privacy Considerations

- Groq sends resume text to its cloud API for analysis.
- Ollama performs inference locally on your machine.
- Use resumes only with appropriate permission.
- Avoid committing resumes or personal information to public repositories.

## Future Improvements

- More advanced candidate name and contact extraction.
- OCR support for scanned PDF resumes.
- Downloadable resume analysis reports.
- More detailed job-description matching.
- Additional resume formats.
- Improved scoring and explainability.

## Author

Developed as part of the **15 Days – 15 AI Agents GitHub Challenge**.

## License

This project is available for educational and portfolio purposes. Add a license file if you intend to distribute it under a specific open-source license.