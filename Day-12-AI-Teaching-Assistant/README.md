# 🎓 AI Teaching Assistant

An AI-powered teaching assistant built with Python, LangGraph, Streamlit, and Ollama. It helps learners understand concepts, generate personalized learning roadmaps, and track their learning progress through persistent SQLite storage.

## 🚀 Features

- **AI Concept Explanation:** Explains topics at beginner, intermediate, and advanced levels.
- **Personalized Learning Roadmaps:** Generates structured learning plans with modules, objectives, and practical activities.
- **Persistent Learner Memory:** Stores learning sessions in a SQLite database.
- **Progress Tracking:** Tracks total learning sessions, unique topics, and the latest topic studied.
- **Learning History:** Displays previously saved learning sessions.
- **Interactive Dashboard:** Provides a Streamlit interface for managing learning sessions.

## 🏗️ Project Architecture

The application uses a LangGraph workflow to coordinate its components.

```text
User Input
    |
    v
Tutor Agent
    |
    v
Learning Planner Agent
    |
    v
Learner Memory (SQLite)
    |
    v
Progress Tracker
    |
    v
Streamlit Dashboard
```

### Main Components

| Component | Responsibility |
|---|---|
| Tutor Agent | Generates concept explanations |
| Learning Planner Agent | Creates personalized learning roadmaps |
| Learner Memory | Stores learning sessions in SQLite |
| Progress Tracker | Calculates learner progress |
| LangGraph Workflow | Coordinates the agents and services |
| Streamlit Dashboard | Provides the user interface |

## 🛠️ Technology Stack

- Python
- LangGraph
- Streamlit
- Ollama
- Qwen 2.5 (0.5B)
- SQLite
- Requests
- Pytest

## 📂 Project Structure

```text
Day-12-AI-Teaching-Assistant/
│
├── src/
│   ├── agents/
│   │   ├── tutor_agent.py
│   │   └── learning_planner_agent.py
│   │
│   ├── graph/
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── llm/
│   │   └── llm_client.py
│   │
│   ├── memory/
│   │   └── learner_memory.py
│   │
│   └── services/
│       └── progress_tracker.py
│
├── tests/
│   ├── test_tutor_agent.py
│   ├── test_learning_planner_agent.py
│   ├── test_learner_memory.py
│   ├── test_progress_tracker.py
│   └── test_workflow.py
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Day-12-AI-Teaching-Assistant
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

### 4. Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull qwen2.5:0.5b
```

Ensure the Ollama service is running.

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

### 6. Launch the application

```bash
streamlit run app.py
```

The dashboard will open in your browser.

## 🧪 Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Results

**45 tests passed successfully.**

The test suite covers:

- Tutor Agent functionality and input validation.
- Learning Planner functionality and input validation.
- SQLite learner memory and data persistence.
- Progress tracking and session history.
- LangGraph workflow integration.

## 💡 How It Works

1. The learner enters their name and selects a topic.
2. The Tutor Agent generates an explanation at the selected knowledge level.
3. The Learning Planner Agent creates a structured learning roadmap.
4. The Memory component saves the generated learning session.
5. The Progress Tracker retrieves and calculates learner progress.
6. The Streamlit dashboard displays the results and learning history.

## 🔮 Future Improvements

- Support for additional LLM providers.
- More advanced learner personalization.
- Learning analytics and progress visualizations.
- Improved long-term learning recommendations.

## 👨‍💻 Project

**AI Teaching Assistant — Day 12 of the 15 Days / 15 AI Agents Challenge.**

Built as part of a hands-on AI agent development portfolio project.