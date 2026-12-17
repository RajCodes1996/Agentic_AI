# AI SQL Database Agent

An AI-powered SQL assistant that converts natural-language questions into SQL queries, validates them, executes them against a read-only SQLite database, and presents the results through an interactive Streamlit interface.

## Features

- **Natural Language to SQL:** Ask questions in plain English and generate SQL queries.
- **Hybrid LLM Support:** Supports Google Gemini and Ollama.
- **Database Schema Inspection:** Automatically inspects database tables, columns, and relationships.
- **SQL Validation:** Uses SQLGlot to parse SQL and reject prohibited operations.
- **Read-Only Query Execution:** Executes queries against SQLite in read-only mode.
- **Result Formatting:** Converts query results into Pandas DataFrames.
- **Interactive Dashboard:** Uses Streamlit to display generated SQL and query results.
- **CSV Export:** Download query results as CSV files.
- **Automated Testing:** Includes pytest tests for core components.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| LLM Providers | Google Gemini, Ollama |
| Database | SQLite |
| ORM | SQLAlchemy |
| SQL Validation | SQLGlot |
| Data Processing | Pandas |
| User Interface | Streamlit |
| Testing | Pytest |

## Project Architecture

```text
Day-06-SQL-Database-Agent/
│
├── config/
│   └── settings.py
│
├── database/
│   ├── db_manager.py
│   ├── models.py
│   ├── seed.py
│   └── schema_inspector.py
│
├── data/
│
├── src/
│   ├── llm/
│   │   └── llm_client.py
│   │
│   ├── sql/
│   │   ├── sql_generator.py
│   │   ├── sql_validator.py
│   │   └── query_executor.py
│   │
│   ├── agent/
│   │   └── sql_agent.py
│   │
│   └── utils/
│       └── result_formatter.py
│
├── tests/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Day-06-SQL-Database-Agent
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

Create a `.env` file using `.env.example` as a template.

For Google Gemini:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-2.5-flash

DATABASE_URL=sqlite:///data/company.db
```

For Ollama:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434

DATABASE_URL=sqlite:///data/company.db
```

Keep your actual `.env` file private. Never commit API keys to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The Streamlit application will open in your browser.

## Example Questions

Try asking:

- Show all employees.
- Which employee has the highest salary?
- List all departments.
- Show the total number of employees in each department.
- Find projects with a budget greater than 100000.

The application generates SQL, validates it, executes it, and displays the results.

## Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

## Security Considerations

This project implements several safeguards:

- SQL queries are parsed and validated before execution.
- Only single SELECT statements are permitted.
- Destructive SQL operations are rejected.
- SQLite query execution uses read-only database access.
- Query results are limited to a configurable maximum number of rows.

**Note:** These safeguards are a learning-project implementation, not a guarantee of production-grade database security. Production deployments should also use database-level permissions, query timeouts, resource limits, and additional SQL security reviews.

## Learning Outcomes

Building this project involved practical implementation of:

- LLM API integration.
- Natural-language-to-SQL generation.
- Database schema introspection.
- SQL parsing and validation.
- Read-only database execution.
- Agent orchestration.
- Pandas-based result processing.
- Streamlit application development.
- Unit and integration testing.

## Project Status

Developed as part of a 15-day AI Agents development challenge, focused on building practical, portfolio-ready AI applications.

**Author:** Your Name

**Note:** Replace the repository URL and author details before publishing.