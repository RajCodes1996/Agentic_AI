# Multi-Agent Research System

A multi-agent AI research application built with **Python, LangGraph, Streamlit, and Ollama**. The system coordinates specialized agents to plan research, generate findings, analyze information, write a structured report, and perform a quality review.

## Features

- **Planner Agent:** Breaks a research topic into actionable research tasks.
- **Research Agent:** Generates research findings using a local LLM.
- **Analysis Agent:** Extracts meaningful statements and key insights.
- **Writer Agent:** Produces a structured Markdown research report.
- **Reviewer Agent:** Checks report completeness, placeholders, and content quality.
- **LangGraph Workflow:** Orchestrates the agents through a sequential workflow.
- **Streamlit Dashboard:** Provides an interactive interface for running research.
- **Report Export:** Download the final report as a Markdown file.
- **Local LLM:** Uses Ollama to run inference locally.

## Architecture

```text
                  USER INPUT
                      |
                      v
               PLANNER AGENT
                      |
                      v
              RESEARCH AGENT
                      |
                      v
              ANALYSIS AGENT
                      |
                      v
                WRITER AGENT
                      |
                      v
               REVIEWER AGENT
                      |
                      v
               FINAL REPORT
```

The workflow is implemented using LangGraph.

### Agent Responsibilities

| Agent | Responsibility | Implementation |
|---|---|---|
| Planner | Creates research tasks | Ollama LLM |
| Researcher | Generates findings | Ollama LLM |
| Analyst | Extracts insights | Python |
| Writer | Builds structured reports | Python |
| Reviewer | Validates report structure and content checks | Python |

The current implementation uses LLM inference for planning and research. The remaining agents use deterministic Python logic.

## Technology Stack

- Python
- LangGraph
- Streamlit
- Ollama
- Requests
- python-dotenv
- Pytest

## Project Structure

```text
Day-11-Multi-Agent-Research-System/
│
├── app.py
├── test_run.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
├── src/
│   ├── agents/
│   │   ├── planner_agent.py
│   │   ├── research_agent.py
│   │   ├── analysis_agent.py
│   │   ├── writer_agent.py
│   │   └── reviewer_agent.py
│   │
│   ├── graph/
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── llm/
│   │   └── llm_client.py
│   │
│   └── services/
│
└── tests/
    ├── test_analysis_agent.py
    ├── test_planner_agent.py
    ├── test_research_agent.py
    ├── test_reviewer_agent.py
    ├── test_state.py
    ├── test_workflow.py
    └── test_writer_agent.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Day-11-Multi-Agent-Research-System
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

### 4. Install and start Ollama

Download Ollama from:

https://ollama.com/

Pull the configured model:

```bash
ollama pull qwen2.5:0.5b
```

Verify installation:

```bash
ollama list
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

Keep `.env` private. Never commit API keys or other secrets.

### 6. Run the application

```bash
streamlit run app.py
```

The Streamlit dashboard will open in your browser.

## Running the Workflow from the Terminal

You can also execute the research workflow without the UI:

```bash
python test_run.py
```

## Running Tests

Execute the complete test suite:

```bash
python -m pytest -v
```

**Current project test baseline: 44 passing tests.**

## Current Limitations

- Research output quality depends on the capabilities of the configured local LLM.
- The current workflow does not perform live web searches or provide verified external citations.
- The reviewer performs deterministic quality checks; approval does not guarantee factual accuracy.
- The workflow is sequential and does not currently implement automatic report revision loops.
- The default lightweight model may produce incomplete or repetitive findings on complex topics.

This project is a portfolio demonstration of multi-agent orchestration, not a substitute for independently verified research.

## Future Improvements

- Integrate web search and source-backed research.
- Add citation generation and source verification.
- Implement conditional reviewer feedback and report revision.
- Support additional LLM providers.
- Improve research evaluation and report quality.

## Author

Developed as part of a **15 Days / 15 AI Agents** portfolio challenge.

## License

This project is intended for educational and portfolio purposes.