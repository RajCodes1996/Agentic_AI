# Day 14 — Autonomous Workflow Agent

An AI-powered autonomous workflow automation system that transforms natural-language goals into structured execution plans, selects appropriate tools, executes tasks, and evaluates workflow performance.

## Overview

The Autonomous Workflow Agent uses a locally hosted Large Language Model to understand user instructions and generate executable workflows.

It follows a structured planning-execution-evaluation architecture, allowing users to automate tasks through a simple Streamlit interface.

## Key Features

- **Natural Language Planning:** Converts user goals into structured workflow plans using an LLM.
- **Intelligent Tool Selection:** Selects appropriate tools based on task requirements.
- **Calculator Tool:** Safely evaluates mathematical expressions using Python AST parsing.
- **File Tool:** Reads and writes files within a restricted workspace.
- **Text Processing Tool:** Supports uppercase, lowercase, title case, reverse, word count, and character count.
- **Sequential Execution:** Executes planned tasks in order.
- **Retry Mechanism:** Supports controlled retries for failed tasks.
- **Workflow Evaluation:** Calculates task success rates and generates execution feedback.
- **Interactive Dashboard:** Provides a Streamlit interface for submitting goals and viewing execution reports.
- **Local LLM Integration:** Uses Ollama for local inference.

## Architecture

The system follows this workflow:

User Goal → Planner Agent → Workflow Plan → Executor Agent → Tool Registry → Tool Execution → Evaluator Agent → Final Report

### Core Components

| Component | Responsibility |
|---|---|
| LLM Client | Communicates with the local Ollama model |
| Planner Agent | Converts natural-language goals into structured tasks |
| Workflow Models | Validates plans and task structures using Pydantic |
| Tool Registry | Registers and manages approved tools |
| Calculator Tool | Performs mathematical calculations |
| File Tool | Performs restricted file operations |
| Text Tool | Performs text transformations |
| Executor Agent | Executes tasks sequentially with controlled retries |
| Evaluator Agent | Evaluates execution results |
| Workflow Service | Coordinates the complete workflow |
| Streamlit App | Provides the interactive user interface |

## Technology Stack

- Python
- Ollama
- Qwen 2.5
- Pydantic
- Streamlit
- Requests
- Pytest
- Python AST

## Project Structure

```text
Day-14-Autonomous-Workflow-Agent/
├── src/
│   ├── agents/
│   │   ├── planner_agent.py
│   │   ├── executor_agent.py
│   │   └── evaluator_agent.py
│   ├── tools/
│   │   ├── calculator_tool.py
│   │   ├── file_tool.py
│   │   ├── text_tool.py
│   │   └── tool_registry.py
│   ├── services/
│   │   └── workflow_service.py
│   ├── llm/
│   │   └── llm_client.py
│   └── models/
│       └── workflow_models.py
├── tests/
├── workspace/
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Day-14-Autonomous-Workflow-Agent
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

Ensure Ollama is installed and running.

Pull the required model:

```bash
ollama pull qwen2.5:0.5b
```

### 5. Configure environment variables

Create a `.env` file:

```env
OLLAMA_MODEL=qwen2.5:0.5b
OLLAMA_BASE_URL=http://localhost:11434
```

### 6. Launch the application

```bash
streamlit run app.py
```

## Example Workflow

**User Goal:**

Calculate 250 + 750 and save the result in a text file named result.txt.

**Generated Workflow:**

1. Calculator Tool evaluates `250 + 750`.
2. File Tool writes the calculated result into `result.txt`.

**Expected File Content:**

```text
250 + 750 = 1000
```

The demonstrated workflow completed both tasks successfully with a reported execution success rate of 100%.

## Testing

The project includes unit tests covering its core components.

Run the complete test suite:

```bash
python -m pytest -v
```

**Latest test results:**

- Total tests: 86
- Passed: 86
- Failed: 0
- Execution time: 3.70 seconds

## Security Considerations

- Calculator expressions are evaluated through a restricted AST-based evaluator rather than unrestricted `eval()`.
- File access is restricted to a dedicated workspace.
- Absolute paths and directory traversal attempts are blocked.
- File operations enforce a 1 MB content limit.
- Only registered tools can be invoked by the executor.
- Task execution is sequential with controlled retries.

## Current Limitations

- Task outputs are not automatically passed into subsequent task inputs.
- Workflow planning depends on the quality and structure of LLM-generated JSON.
- Execution is sequential rather than parallel.
- The application currently uses a local Ollama model.

## Future Improvements

- Automatic context and output transfer between workflow tasks.
- Persistent workflow execution history.
- Human approval checkpoints for sensitive operations.
- Parallel task execution.
- Additional integrations and external tools.
- Improved plan validation and recovery mechanisms.

## Learning Outcomes

Through this project, I explored and implemented:

- Autonomous AI agent architecture.
- LLM-powered task planning.
- Structured output validation using Pydantic.
- Tool registration and execution.
- Safe tool design.
- Sequential workflow orchestration.
- Retry handling and error management.
- Automated testing with Pytest.
- Interactive AI application development using Streamlit.

---

**Day 14 of the 15 Days — 15 AI Agents Portfolio Challenge.**