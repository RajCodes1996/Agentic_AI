# 🔍 GitHub Repository Analyzer

An AI-powered GitHub repository analysis tool built with **Python, LangGraph, Streamlit, and Ollama**. It analyzes public GitHub repositories, explores their structure, identifies programming languages and dependencies, and generates AI-powered code insights.

## 🚀 Overview

Understanding a large GitHub repository can be time-consuming. The GitHub Repository Analyzer automates this process through a multi-stage analysis workflow.

Simply provide a public GitHub repository URL, and the application will:

- Retrieve repository metadata using the GitHub REST API.
- Explore files, directories, and repository structure.
- Identify programming languages.
- Extract dependencies from supported dependency files.
- Fetch selected source files for analysis.
- Generate AI-powered code insights using Ollama.
- Present results through an interactive Streamlit dashboard.
- Export the final analysis as a JSON report.

## ✨ Features

### 1. Repository Metadata
Retrieves important repository information, including:
- Repository name and description.
- GitHub URL.
- Stars and forks.
- Primary language.
- Default branch.
- Open issues.

### 2. Repository Structure Analysis
- Counts total files and directories.
- Identifies file extensions.
- Detects important project files.
- Lists top-level files and directories.
- Reports whether the GitHub repository tree is truncated.

### 3. Programming Language Detection
Identifies programming languages based on repository file extensions and provides a breakdown of detected languages.

### 4. Dependency Analysis
Extracts dependencies from supported files, including:
- `requirements.txt`
- `package.json`

### 5. AI-Powered Code Analysis
Uses a local Ollama language model to analyze selected source files and generate technical insights.

The implementation includes limits on the number of files and the amount of source code sent to the model to keep analysis manageable.

### 6. LangGraph Workflow
Orchestrates repository analysis through a structured workflow:

1. Fetch repository information.
2. Analyze repository structure.
3. Fetch selected source files.
4. Analyze languages and dependencies.
5. Generate AI code analysis.
6. Build the final analysis report.

### 7. Interactive Streamlit Dashboard
Provides an interface to:
- Enter a GitHub repository URL.
- Start repository analysis.
- View repository metrics.
- Explore structure and dependencies.
- Read AI-generated code insights.
- Download the final JSON report.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Workflow orchestration |
| Streamlit | Interactive dashboard |
| Ollama | Local LLM inference |
| Qwen 2.5 (0.5B) | AI code analysis model |
| GitHub REST API | Repository data retrieval |
| Requests | HTTP communication |
| Pytest | Automated testing |

## 📂 Project Structure

```text
Day-13-GitHub-Repository-Analyzer/
│
├── src/
│   ├── agents/
│   │   └── code_analysis_agent.py
│   │
│   ├── analyzers/
│   │   ├── repository_analyzer.py
│   │   └── dependency_analyzer.py
│   │
│   ├── graph/
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── llm/
│   │   └── llm_client.py
│   │
│   └── services/
│       └── repository_fetcher.py
│
├── tests/
│   ├── test_repository_fetcher.py
│   ├── test_repository_analyzer.py
│   ├── test_dependency_analyzer.py
│   ├── test_llm_client.py
│   ├── test_code_analysis_agent.py
│   ├── test_repository_file_fetcher.py
│   └── test_workflow.py
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.11 or later.
- Git.
- Ollama.
- A GitHub Personal Access Token (recommended to increase API rate limits).

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/Day-13-GitHub-Repository-Analyzer.git

cd Day-13-GitHub-Repository-Analyzer
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_personal_access_token
```

Keep your GitHub token private. Never commit your `.env` file to GitHub.

### Step 5: Configure Ollama

Install Ollama and pull the model:

```bash
ollama pull qwen2.5:0.5b
```

Make sure the Ollama service is running before starting an analysis.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The Streamlit dashboard will open in your browser.

## 🧪 Running Tests

The project includes automated tests for the repository fetcher, analyzers, LLM client, code analysis agent, file fetching, and LangGraph workflow.

Run the complete test suite:

```bash
python -m pytest -v
```

## 📊 Example Usage

1. Launch the Streamlit application.
2. Enter a public GitHub repository URL.

Example:

```text
https://github.com/RajCodes1996/Agentic_AI
```

3. Click **Analyze Repository**.
4. Wait for the analysis workflow to finish.
5. Explore the generated results through the dashboard tabs.

The application presents repository metadata, file structure, language statistics, dependencies, AI-generated code insights, and a downloadable JSON report.

## 🔐 Security and Limitations

- Designed for public GitHub repositories.
- GitHub API access is subject to rate limits.
- A GitHub token is recommended for authenticated API requests.
- File fetching is restricted by configured file-count and file-size limits.
- AI analysis is limited to selected source files.
- Language and dependency detection depend on supported file extensions and manifest formats.
- AI-generated analysis may require human verification.
- Local inference performance depends on available hardware and the selected Ollama model.

## 🔮 Future Improvements

Potential enhancements include:

- Intelligent source-file selection.
- Support for analyzing individual project directories in monorepositories.
- Additional dependency manifest support.
- Security and vulnerability analysis.
- Code quality and maintainability scoring.
- Architecture visualization.
- Support for additional LLM providers.
- Comparative analysis between repository versions.

## 🎯 Learning Outcomes

This project demonstrates practical implementation of:

- GitHub REST API integration.
- Python application architecture.
- Repository metadata and source-code extraction.
- Automated programming-language and dependency detection.
- Local LLM integration using Ollama.
- AI agent development.
- LangGraph state management and workflow orchestration.
- Streamlit dashboard development.
- Unit testing and integration testing.

## 👨‍💻 Author

**AI Agent Portfolio Challenge — Day 13 of 15**

Built as part of a hands-on challenge to develop 15 practical AI agents and strengthen real-world AI/ML engineering skills.

---

⭐ If you find this project interesting, consider giving the repository a star!