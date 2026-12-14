# 🚀 Agent 05 — Personal Productivity Agent

### An AI-powered productivity assistant to manage tasks, prioritize work, break down complex goals, and generate intelligent daily schedules.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?logo=streamlit)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black?logo=ollama)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google)
![Tests](https://img.shields.io/badge/Tests-53%20Passed-success)
![Status](https://img.shields.io/badge/Project-Completed-brightgreen)

---

## 📌 Project Overview

The **Personal Productivity Agent** is Agent 05 of my *15 Days to Build 15 AI Agents* challenge.

It is designed to help users manage their daily workload more effectively through task management, intelligent prioritization, automated task breakdown, and time-based scheduling.

Instead of simply maintaining a to-do list, this project combines traditional Python-based productivity logic with AI-powered natural language capabilities.

The system helps users:

- Organize and manage daily tasks.
- Identify high-priority activities.
- Break complex tasks into manageable subtasks.
- Generate schedules based on available time.
- Persist tasks using SQLite.
- Interact with productivity functionality through an AI-powered interface.

The project follows a modular architecture to keep business logic, persistence, AI integration, orchestration, and user interface components maintainable and extensible.

## ✨ Key Features

### 1. Task Management Engine
- Create, retrieve, update, and delete tasks.
- Track pending and completed tasks.
- Set task descriptions and deadlines.
- Assign estimated completion times.
- Define task importance and urgency.
- Support parent tasks and subtasks.
- Validate task inputs.

### 2. Intelligent Task Prioritization
- Calculate task priority scores.
- Evaluate importance and urgency.
- Apply deadline-based priority bonuses.
- Identify overdue tasks.
- Categorize tasks into priority levels:
  - High
  - Medium
  - Low
- Automatically rank tasks based on calculated priority.
- Exclude completed tasks from priority rankings.

### 3. Automated Task Breakdown
- Break larger tasks into smaller subtasks.
- Maintain parent-child task relationships.
- Make complex objectives easier to execute.
- Support structured task decomposition.

### 4. Intelligent Scheduling Engine
- Generate schedules based on task priorities.
- Allocate time slots to tasks.
- Respect available working time.
- Calculate remaining available minutes.
- Identify tasks that cannot fit into the schedule.
- Exclude completed tasks.
- Schedule subtasks instead of their parent tasks when applicable.

### 5. SQLite Persistent Storage
- Store tasks in a SQLite database.
- Preserve task information across application restarts.
- Implement repository-based database access.
- Support CRUD operations.
- Convert database date and datetime values into Python objects.
- Use isolated temporary databases during testing.

### 6. Hybrid LLM Integration
Designed around a hybrid LLM architecture:

- **Ollama:** Local LLM inference.
- **Google Gemini:** Cloud-based LLM inference.

The hybrid architecture supports AI-powered natural language interactions while keeping deterministic productivity operations within Python business logic.

### 7. Interactive Dashboard
A Streamlit-based interface provides access to the productivity agent's functionality, allowing users to interact with tasks, priorities, subtasks, and schedules.

---

## 🏗️ System Architecture

The project follows a modular architecture with clearly separated responsibilities.

```text
                   ┌──────────────────────────┐
                   │       User Interface     │
                   │        Streamlit         │
                   └────────────┬─────────────┘
                                │
                                ▼
                   ┌──────────────────────────┐
                   │    Agent Orchestrator    │
                   │                          │
                   └────────────┬─────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
              ▼                 ▼                 ▼
      ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
      │ Task Manager │  │ Prioritization│  │ Task         │
      │              │  │ Engine        │  │ Breakdown    │
      └──────────────┘  └──────────────┘  └──────────────┘
              │                 │                 │
              └─────────────────┼─────────────────┘
                                │
                                ▼
                   ┌──────────────────────────┐
                   │    Scheduling Engine     │
                   └────────────┬─────────────┘
                                │
                 ┌──────────────┴──────────────┐
                 │                             │
                 ▼                             ▼
       ┌──────────────────┐          ┌──────────────────┐
       │   Hybrid LLM     │          │  SQLite Database │
       │ Ollama + Gemini  │          │   Persistence    │
       └──────────────────┘          └──────────────────┘
```

*The diagram represents the logical architecture. Individual modules communicate through their defined service interfaces.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core programming language |
| SQLite | Persistent task storage |
| Streamlit | Interactive user interface |
| Ollama | Local LLM inference |
| Google Gemini | Cloud LLM inference |
| Pytest | Unit and integration testing |
| python-dotenv | Environment variable management |

## 📂 Project Structure

```text
Day-05-Personal-Productivity-Agent/
│
├── src/
│   ├── task_manager/
│   │   ├── __init__.py
│   │   ├── task.py
│   │   └── task_service.py
│   │
│   ├── prioritization/
│   │   ├── __init__.py
│   │   └── priority_engine.py
│   │
│   ├── breakdown/
│   │   ├── __init__.py
│   │   └── breakdown_engine.py
│   │
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── scheduling_engine.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   └── task_repository.py
│   │
│   └── ...
│
├── tests/
│   ├── test_task_service.py
│   ├── test_priority_engine.py
│   ├── test_breakdown_engine.py
│   ├── test_scheduling_engine.py
│   ├── test_task_repository.py
│   └── ...
│
├── data/
│   └── productivity.db
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── app.py
```

*The structure above highlights the main modules. Additional files may be present depending on the final implementation.*

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Prerequisites

Make sure you have installed:

- Python 3.11 or later
- Git
- Ollama (if using local LLM inference)
- A Google Gemini API key (if using the Gemini provider)

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate into the project:

```bash
cd Day-05-Personal-Productivity-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Use `.env.example` as a reference.

Example:

```env
LLM_PROVIDER=hybrid

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:0.5b

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_gemini_model
```

Use the exact environment variable names and model configuration supported by your implementation.

**Important:** Never commit your actual `.env` file or API credentials to GitHub.

### 5. Configure Ollama

If you intend to use the local provider, install and start Ollama.

Pull the model configured in your environment:

```bash
ollama pull qwen2.5:0.5b
```

Verify the installed model:

```bash
ollama list
```

Make sure the Ollama service is running before using local inference.

### 6. Run the Application

If your Streamlit entry point is `app.py`:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

---

## 🧪 Testing

Testing is an important part of this project.

The project uses **Pytest** to validate task management, prioritization, task breakdown, scheduling, and SQLite repository functionality.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

### Latest Test Results

![Tests Passed](https://img.shields.io/badge/Tests-53%20Passed-success)

```text
============================= test session starts =============================

53 passed in 7.38s

============================== 53 passed ==============================
```

**Verified result:**
- Total tests: 53
- Passed: 53
- Failed: 0

The test suite covers:

- Task creation and validation.
- Task updates and deletion.
- Priority score calculation.
- Deadline bonuses.
- Completed-task exclusion.
- Task breakdown.
- Schedule generation.
- Available-time constraints.
- SQLite CRUD operations.
- Database-backed task management.

---

## 🧠 Engineering Concepts Demonstrated

This project demonstrates practical application of:

- Modular Python architecture.
- Object-oriented programming.
- Dataclasses.
- Separation of concerns.
- Repository pattern.
- Dependency injection.
- SQLite persistence.
- CRUD operations.
- Input validation.
- Priority scoring algorithms.
- Task scheduling algorithms.
- Parent-child task relationships.
- LLM provider abstraction.
- Environment-based configuration.
- Unit and integration testing.
- Test isolation using temporary databases.

## 🔮 Future Improvements

Potential future enhancements include:

- Calendar integration.
- Recurring tasks.
- Notifications and reminders.
- Productivity analytics.
- Weekly productivity reports.
- More advanced scheduling constraints.
- User authentication and multi-user support.
- Task completion analytics.
- Improved LLM fallback and observability.
- Deployment to a cloud platform.

## 🎯 Project Goal

The purpose of this project is to demonstrate how AI agents can go beyond simple chatbot interactions and perform useful, structured productivity operations.

By combining deterministic Python logic, persistent storage, LLM capabilities, and an interactive interface, this project explores how an AI-powered assistant can help users turn complex goals into manageable and actionable work.

## 👨‍💻 Author

**RajRishi Yadav**

AI/ML Developer | Python | Machine Learning | Generative AI | AI Agents

### 15 Days — 15 AI Agents Challenge

Agent 05 of my personal AI engineering portfolio challenge.

---

⭐ If you find this project interesting, consider giving the repository a star!