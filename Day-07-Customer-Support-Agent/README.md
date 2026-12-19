# 🎧 AI Customer Support & Ticket Triage Agent

An AI-powered customer support automation system built with Python, Gemini, Ollama, SQLAlchemy and Streamlit.

The agent automatically analyzes customer support tickets, classifies issues, detects customer sentiment, determines ticket priority, generates empathetic responses and routes tickets to the appropriate department.

## 🚀 Features

- **AI Ticket Classification:** Automatically categorizes tickets into Billing, Technical, Account, Shipping and General.
- **Sentiment Analysis:** Identifies positive, neutral and negative customer sentiment.
- **Priority Detection:** Assigns Low, Medium, High or Critical priority.
- **AI Response Generation:** Generates professional and empathetic customer-facing responses.
- **Intelligent Department Routing:** Routes tickets to the appropriate support department.
- **Ticket Management:** Creates, retrieves and updates customer support tickets.
- **Persistent Storage:** Stores customer and ticket information using SQLite.
- **Interactive Dashboard:** Streamlit dashboard for submitting and monitoring tickets.
- **Hybrid LLM Support:** Supports Google Gemini and locally hosted Ollama models.

## 🏗️ Architecture

The application follows a modular, service-oriented architecture.

```text
Customer Ticket
      |
      v
  SupportAgent
      |
      +---- TicketClassifier
      |
      +---- TicketAnalyzer
      |
      +---- ResponseGenerator
      |
      +---- TicketService
                 |
                 v
           SQLite Database
                 |
                 v
          Streamlit Dashboard
```

### Core Components

| Component | Responsibility |
|---|---|
| SupportAgent | Orchestrates the ticket-processing workflow |
| TicketClassifier | Identifies the ticket category |
| TicketAnalyzer | Detects sentiment and priority |
| ResponseGenerator | Generates customer-facing responses |
| TicketService | Handles ticket persistence and department routing |
| LLMClient | Provides a unified Gemini/Ollama interface |
| DatabaseManager | Manages database connections and sessions |

## 🛠️ Technology Stack

- **Language:** Python
- **LLMs:** Google Gemini, Ollama
- **LLM SDK:** Google GenAI SDK
- **Backend:** Python service architecture
- **Database:** SQLite
- **ORM:** SQLAlchemy
- **Data Processing:** Pandas
- **Frontend:** Streamlit
- **Testing:** Pytest
- **Configuration:** Python Dotenv

## 📁 Project Structure

```text
Day-07-Customer-Support-Agent/
│
├── config/
│   └── __init__.py
│
├── database/
│   ├── __init__.py
│   ├── models.py
│   └── db_manager.py
│
├── data/
│
├── src/
│   ├── llm/
│   │   ├── __init__.py
│   │   └── llm_client.py
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   └── support_agent.py
│   │
│   ├── services/
│   │   ├── ticket_classifier.py
│   │   ├── ticket_analyzer.py
│   │   ├── response_generator.py
│   │   └── ticket_service.py
│   │
│   └── utils/
│       └── __init__.py
│
├── tests/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Day-07-Customer-Support-Agent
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

Create a `.env` file in the project root using `.env.example` as a template.

```env
LLM_PROVIDER=gemini

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434

DATABASE_URL=sqlite:///data/support.db
```

Choose your preferred provider:

- `gemini` — Uses Google's Gemini API.
- `ollama` — Uses a locally running Ollama model.

For Ollama, ensure Ollama is installed, running and has the configured model available.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 🖥️ Application Usage

### Submit Ticket

Enter the customer's:

- Name
- Email
- Ticket subject
- Issue description

Click **Process Ticket** to initiate the AI workflow.

The system generates:

- Ticket ID
- Predicted category
- Customer sentiment
- Ticket priority
- Assigned department
- AI-generated customer response

### Ticket Dashboard

The dashboard provides:

- Total ticket count
- Open ticket count
- Critical ticket count
- Resolved ticket count
- Complete ticket listing
- Priority distribution
- Status distribution
- Ticket status management

## 🧪 Testing

Run the complete automated test suite:

```bash
python -m pytest tests/ -v
```

**Latest reported test result:**

```text
35 passed in 3.30s
```

## 🧠 Key Engineering Concepts

This project demonstrates practical implementation of:

1. LLM API integration.
2. Prompt engineering.
3. Modular AI service design.
4. AI workflow orchestration.
5. Natural-language ticket classification.
6. Sentiment analysis and priority detection.
7. Database design and ORM operations.
8. Automated testing with Pytest.
9. Interactive AI application development.

## 🔮 Future Improvements

Potential extensions include:

- Automatic email notifications.
- Human-in-the-loop ticket approval.
- Knowledge-base RAG integration.
- Customer conversation history.
- SLA monitoring and escalation.
- Advanced analytics and reporting.

## ⚠️ Important Notes

- AI classifications and generated responses should be reviewed for important customer-support decisions.
- The current application generates suggested responses but does not automatically send them.
- Refunds and other external account actions are not performed by the agent.
- Never commit API keys or your `.env` file to GitHub.

## 👨‍💻 Project

**15 Days | 15 AI Agents Challenge**

Day 07 — AI Customer Support & Ticket Triage Agent

Built with Python, LLMs and Agentic AI engineering principles.