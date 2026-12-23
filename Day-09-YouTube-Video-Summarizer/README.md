# 🎥 YouTube Video Summarizer

An AI-powered YouTube Video Summarizer that extracts video transcripts, cleans the extracted text, and generates structured, meaningful summaries using Large Language Models (LLMs).

Built as **Day 09** of my challenge: **15 Days – 15 AI Agents**.

## 🚀 Project Overview

Watching lengthy YouTube videos can be time-consuming. This AI agent simplifies the process by converting video transcripts into concise, structured summaries.

Simply provide a YouTube video URL, select your preferred LLM provider, and let the agent extract the transcript and generate an AI-powered summary.

## ✨ Features

- **YouTube Transcript Extraction:** Automatically retrieves available video transcripts.
- **Transcript Cleaning:** Removes unnecessary music symbols, noise markers, and unwanted whitespace.
- **AI-Powered Summarization:** Generates structured summaries using LLMs.
- **Hybrid LLM Support:** Supports both Ollama and Google Gemini.
- **Structured Output:** Organizes summaries into four sections:
  - Video Overview
  - Key Points
  - Important Takeaways
  - Conclusion
- **Streamlit Interface:** Simple and interactive web application.
- **Download Functionality:** Download generated summaries and cleaned transcripts as text files.
- **Input Validation:** Handles invalid URLs, missing transcripts, and empty processed content.
- **Unit Testing:** Comprehensive automated test coverage.

## 🧠 How It Works

The agent follows a sequential processing pipeline:

1. **User Input:** The user provides a YouTube video URL.
2. **Transcript Extraction:** Retrieves available captions using the YouTube Transcript API.
3. **Transcript Processing:** Cleans the extracted transcript by removing unwanted symbols and noise.
4. **AI Summarization:** Sends the cleaned transcript and summarization instructions to the selected LLM.
5. **Result Generation:** Produces a structured summary.
6. **Download:** Allows users to download the summary and cleaned transcript.

## 🏗️ Project Architecture

```text
Day-09-YouTube-Video-Summarizer/
│
├── src/
│   ├── llm/
│   │   └── llm_client.py
│   │
│   └── services/
│       ├── youtube_transcript.py
│       ├── transcript_processor.py
│       ├── summarizer.py
│       └── video_intelligence.py
│
├── tests/
│   ├── test_llm_client.py
│   ├── test_transcript_processor.py
│   ├── test_youtube_transcript.py
│   └── test_video_intelligence.py
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web interface |
| Ollama | Local LLM inference |
| Google Gemini | Cloud-based LLM inference |
| YouTube Transcript API | Transcript extraction |
| Pytest | Automated testing |
| Python-dotenv | Environment configuration |

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Day-09-YouTube-Video-Summarizer
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

For Gemini, configure your API key:

```env
GEMINI_API_KEY=your_google_gemini_api_key
```

Keep your API key private. Never commit `.env` to GitHub.

### 5. Configure Ollama (Optional)

Install Ollama and download a model:

```bash
ollama pull qwen2.5:0.5b
```

Ensure the Ollama service is running before selecting it in the application.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧪 Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Results

**37 tests passed successfully.**

The test suite covers:

- LLM client functionality
- Ollama and Gemini provider handling
- YouTube URL validation
- Transcript extraction
- Transcript cleaning and processing
- Empty transcript handling
- Summarization functionality
- Video intelligence orchestration

## 📌 Example Usage

1. Launch the Streamlit application.
2. Paste a valid YouTube video URL.
3. Select either Ollama or Gemini.
4. Click **Analyze Video**.
5. View the generated AI summary.
6. Expand the transcript section to inspect the cleaned transcript.
7. Download the summary or transcript.

## 🔐 Error Handling

The application handles several common scenarios:

- Empty YouTube URL.
- Invalid YouTube URL.
- Unavailable video transcript.
- Empty transcript after processing.
- Empty summarization input.
- LLM provider failures.

## 🎯 Learning Outcomes

Through this project, I strengthened my understanding of:

- Working with external APIs.
- Extracting and processing YouTube transcripts.
- Text cleaning and preprocessing.
- Integrating multiple LLM providers.
- Designing modular AI service architectures.
- Building AI-powered applications with Streamlit.
- Implementing unit tests using Pytest.
- Handling errors across multi-stage AI pipelines.

## 🔮 Future Improvements

- Support for multilingual transcripts.
- Timestamp-based chapter summaries.
- Automatic language detection.
- Export summaries to PDF and Markdown.
- Support for longer transcripts through chunking.
- Retrieval-based question answering over video transcripts.

## 👨‍💻 Challenge Progress

**15 Days – 15 AI Agents**

| Day | Project | Status |
|---|---|---|
| 09 | YouTube Video Summarizer | ✅ Completed |

---

**Built with Python, LLMs, and a passion for Agentic AI.** 🚀