# 📧 AI Email Assistant Agent

An AI-powered Email Assistant built with Python, Streamlit, and Large Language Models (LLMs). It analyzes emails, generates concise summaries, classifies messages, extracts important information, and drafts professional email replies.

The project supports both **Google Gemini and Ollama**, providing a hybrid LLM configuration that supports cloud-based and locally hosted models.

## 🚀 Features

- **Email Summarization:** Generates concise summaries of lengthy emails.
- **Email Classification:** Categorizes emails into Work, Personal, Promotional, Finance, Technical, or Other.
- **Urgency Detection:** Identifies Low, Medium, High, and Critical priority levels.
- **Sentiment Analysis:** Detects Positive, Neutral, and Negative sentiment.
- **Smart Reply Generation:** Creates professional email replies with customizable instructions.
- **Information Extraction:** Extracts sender details, recipients, names, dates, deadlines, action items, and key information.
- **Structured Outputs:** Uses Pydantic models to validate LLM-generated responses.
- **Hybrid LLM Support:** Supports Gemini and locally running Ollama models.
- **Interactive Dashboard:** Provides a Streamlit interface for email analysis.

## 🏗️ Architecture

The project follows a modular service-based architecture.

```text
User Input (Email)
       |
       v
   Email Agent
       |
       +----------------------+
       |          |           |
       v          v           v
  Summarizer  Classifier  Information
                           Extractor
       |
       v
  Reply Generator
       |
       v
 Structured Analysis Result
       |
       v
 Streamlit Dashboard
```

### Project Structure

```text
Day-08-Email-Assistant-Agent/
│
├── config/
│   └── __init__.py
│
├── data/
│
├── src/
│   ├── agent/
│   │   ├── __init__.py
│   │   └── email_agent.py
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   └── llm_client.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── email_schemas.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── email_summarizer.py
│   │   ├── email_classifier.py
│   │   ├── email_reply_generator.py
│   │   └── email_extractor.py
│   │
│   ├── utils/
│   │   └── __init__.py
│
├── tests/
│   ├── test_email_schemas.py
│   ├── test_email_summarizer.py
│   ├── test_email_classifier.py
│   ├── test_email_reply_generator.py
│   ├── test_email_extractor.py
│   └── test_email_agent.py
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web interface |
| Google Gemini | Cloud-based LLM |
| Ollama | Local LLM execution |
| Pydantic | Data validation and structured outputs |
| Pandas | Data handling dependency |
| python-dotenv | Environment variable management |
| Pytest | Automated testing |

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Day-08-Email-Assistant-Agent.git
```

```bash
cd Day-08-Email-Assistant-Agent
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

Create a `.env` file in the project root using `.env.example` as a reference.

```env
LLM_PROVIDER=gemini

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

**Important:** Never commit your `.env` file or expose your API keys.

## 🤖 LLM Configuration

### Option 1: Google Gemini

1. Obtain an API key from Google AI Studio.
2. Add the key to your `.env` file.
3. Set:

```env
LLM_PROVIDER=gemini
```

### Option 2: Ollama (Local LLM)

1. Install Ollama.
2. Download a supported model:

```bash
ollama pull qwen2.5:0.5b
```

3. Start the Ollama service.
4. Configure:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

The Ollama implementation uses JSON-mode generation for more reliable structured outputs.

## ▶️ Running the Application

Start the Streamlit dashboard:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

### How It Works

1. Select the preferred LLM provider.
2. Paste the email content into the input area.
3. Optionally provide instructions for the generated reply.
4. Click **Analyze Email**.
5. Explore the results through four dashboard tabs:
   - Summary
   - Classification
   - Extraction
   - Draft Reply

The agent executes its four analysis services sequentially and combines their outputs into a validated structured result.

## 🧪 Testing

The project uses Pytest for automated unit testing.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

**Latest recorded test result:**

```text
44 passed in 8.23s
```

The service and orchestration tests use mocked LLM responses to validate functionality without consuming API quota. A separate manual end-to-end run confirmed successful analysis using Ollama.

## 🔐 Design Considerations

- Pydantic validation helps enforce consistent output structures.
- Empty email inputs are rejected.
- Invalid JSON responses are handled.
- Email content is treated as untrusted input.
- The agent is designed to avoid inventing missing information.
- LLM provider selection is configurable through environment variables.

## 🔮 Future Improvements

- Gmail API integration for reading and organizing emails.
- Automatic email thread summarization.
- Email attachment analysis.
- Email reply history and conversation context.
- Email priority dashboard and analytics.
- Persistent email analysis history.

## 📌 Project Scope

This version processes email content supplied manually through the dashboard. It generates reply drafts but does not connect to an email account or automatically send messages.

## 👨‍💻 Author

Developed as part of a **15 Days – 15 AI Agents Challenge**, focused on building practical AI-powered applications and strengthening hands-on AI/ML engineering skills.

---

⭐ If you find this project useful, consider giving the repository a star!