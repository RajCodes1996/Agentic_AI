# AGENT 04 — DATA ANALYST AGENT
## Complete Project Handover & Development Continuation Guide

Handover Date: 7 December 2026
Challenge: 15 Days to Build 15 AI Agents
Project: Day-04-Data-Analyst-Agent
Deadline: 2 Days Remaining
Current Status: Core Data Processing and EDA Completed

---

# 1. IMPORTANT INSTRUCTIONS FOR THE NEXT GPT

You are continuing an existing AI Agent development project.

DO NOT start the project from scratch.

The user is participating in a challenge:

"15 Days to Build 15 AI Agents"

The goal is to build 15 practical AI agents and publish them on GitHub
to strengthen the user's AI/ML portfolio.

The user has already completed:

1. Agent 01 — AI Research Assistant
2. Agent 02 — PDF Intelligence / RAG Agent
3. Agent 03 — Web Search Agent

Currently, the user is developing:

4. Agent 04 — Data Analyst Agent

Your responsibilities:

- Continue from the existing implementation.
- Do not unnecessarily redesign completed modules.
- Provide practical development guidance.
- Give complete code when implementing files.
- Provide exact Windows PowerShell commands.
- Test every module.
- Debug errors collaboratively.
- Maintain a TODO/completion tracker after every development step.
- Do not introduce quizzes.
- Do not assume a task is completed without evidence.
- Prioritize completing a working application within the deadline.

IMPORTANT:

The user prefers engineering-focused development rather than
theoretical explanations or quizzes.

Always show:

1. What has been completed.
2. What is currently being implemented.
3. What remains.

---

# 2. PROJECT OVERVIEW

Project Name:

Day-04-Data-Analyst-Agent

Project Location:

C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent

Objective:

Develop an AI-powered Data Analyst Agent capable of analyzing
uploaded datasets, performing exploratory data analysis, detecting
data-quality problems, generating visualizations, answering
supported analytical questions, and producing reports.

The application should allow users to upload CSV or Excel files
and receive meaningful insights without manually performing
every data-analysis operation.

Expected workflow:

1. Upload CSV/Excel dataset.
2. Load the dataset.
3. Validate the dataset.
4. Display dataset information.
5. Generate a data profile.
6. Analyze data quality.
7. Perform exploratory data analysis.
8. Generate visualizations.
9. Accept supported natural-language questions.
10. Execute analytical operations.
11. Generate AI-powered explanations.
12. Generate a downloadable report.

The application should have a Streamlit interface.

---

# 3. TECHNOLOGY STACK

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Data Processing | Pandas |
| Numerical Operations | NumPy |
| Visualization | Matplotlib |
| Advanced Visualization | Seaborn |
| Frontend | Streamlit |
| Configuration | python-dotenv |
| Excel Processing | OpenPyXL |
| Testing | Pytest |
| Local LLM | Ollama |
| Cloud LLM | Gemini |
| Architecture | Custom Python Modules |

Development Environment:

- OS: Windows
- Terminal: PowerShell
- Python: 3.11.9
- Pytest: 9.2.0
- Virtual Environment: .venv
- Ollama Version previously reported: 0.40.18
- Default Ollama Model: qwen2.5:0.5b

Configuration:

- Maximum upload size: 50 MB
- Supported formats: CSV, XLSX, XLS

The application should remain useful even when an LLM is unavailable.

---

# 4. PROJECT ARCHITECTURE

The intended architecture is:

Day-04-Data-Analyst-Agent/
│
├── config/
│   └── settings.py
│
├── src/
│   │
│   ├── data/
│   │   ├── data_loader.py
│   │   ├── data_validator.py
│   │   ├── data_profiler.py
│   │   └── data_quality.py
│   │
│   ├── analysis/
│   │   ├── eda_engine.py
│   │   ├── query_interpreter.py
│   │   └── analysis_executor.py
│   │
│   ├── visualization/
│   │   ├── visualization_engine.py
│   │   └── chart_generator.py
│   │
│   ├── llm/
│   │   ├── llm_client.py
│   │   └── insight_generator.py
│   │
│   ├── reporting/
│   │   └── report_generator.py
│   │
│   └── pipeline/
│       └── analysis_pipeline.py
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_data_validator.py
│   ├── test_data_profiler.py
│   ├── test_data_quality.py
│   ├── test_eda_engine.py
│   ├── test_visualization_engine.py
│   ├── test_query_interpreter.py
│   ├── test_analysis_executor.py
│   ├── test_llm_client.py
│   ├── test_insight_generator.py
│   └── test_report_generator.py
│
├── sample_data/
│
├── app.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md

NOTE:
This is the intended architecture. Verify the actual project
directory before creating files. Some modules are still pending.

---

# 5. COMPLETED DEVELOPMENT WORK

The following components have already been implemented
and tested.

## 5.1 Project Setup and Configuration

STATUS: COMPLETED

The project structure and configuration were initialized.

Configuration includes:

- Supported file formats.
- Maximum upload size.
- LLM configuration.
- Environment configuration.

## 5.2 Data Loader

STATUS: COMPLETED

File:

src/data/data_loader.py

Tests:

tests/test_data_loader.py

Test Results:

6/6 PASSED

Responsibilities:

- Load CSV files.
- Load Excel files.
- Convert uploaded data into Pandas DataFrames.
- Handle unsupported file formats.
- Provide a consistent loading interface.

## 5.3 Data Validator

STATUS: COMPLETED

File:

src/data/data_validator.py

Tests:

tests/test_data_validator.py

Test Results:

8/8 PASSED

Responsibilities:

- Validate loaded datasets.
- Check dataset usability.
- Detect invalid dataset conditions.
- Provide validation results and useful errors.

## 5.4 Data Profiler

STATUS: COMPLETED

File:

src/data/data_profiler.py

Tests:

tests/test_data_profiler.py

Test Results:

10/10 PASSED

Responsibilities:

- Generate dataset summaries.
- Inspect numerical columns.
- Inspect categorical columns.
- Generate descriptive statistics.
- Provide structured profiling information.

## 5.5 Data Quality Analyzer

STATUS: COMPLETED

File:

src/data/data_quality.py

Tests:

tests/test_data_quality.py

Test Results:

9/9 PASSED

Responsibilities:

- Detect missing values.
- Detect duplicate records.
- Identify potential outliers.
- Analyze dataset quality.
- Generate data-quality findings.

A bug was encountered involving high-cardinality columns.

The issue was fixed so that high cardinality alone does not
incorrectly trigger a poor data-quality status.

All 9 tests passed after the correction.

## 5.6 Exploratory Data Analysis Engine

STATUS: COMPLETED

File:

src/analysis/eda_engine.py

Tests:

tests/test_eda_engine.py

Test Results:

11/11 PASSED

Responsibilities:

- Numerical analysis.
- Categorical analysis.
- Correlation analysis.
- Skewness analysis.
- Automatic insight generation.

The EDA engine has been successfully implemented and tested.

---

# 6. LATEST VERIFIED TEST RESULTS

The complete test suite was executed using:

python -m pytest tests/ -v

Latest recorded result:

44 PASSED

Execution time:

5.21 seconds

Test breakdown:

| Module | Tests Passed |
|---|---:|
| Data Loader | 6 |
| Data Validator | 8 |
| Data Profiler | 10 |
| Data Quality Analyzer | 9 |
| EDA Engine | 11 |
| TOTAL | 44 |

This is the latest verified baseline.

IMPORTANT:

Run the tests again before making changes to establish
the current state of the local project.

Do not assume that the test suite still has 44 passing tests
if files have changed since this handover.

---

# 7. CURRENT DEVELOPMENT POSITION

The next task is:

VISUALIZATION ENGINE

Planned files:

src/visualization/visualization_engine.py

tests/test_visualization_engine.py

The following commands were planned:

New-Item src/visualization/visualization_engine.py

New-Item tests/test_visualization_engine.py

These commands were planned but their execution was not verified.

Check whether the files already exist before creating them.

## Visualization Engine Requirements

Implement the following visualizations:

1. Histogram
2. Bar Chart
3. Box Plot
4. Correlation Heatmap
5. Scatter Plot

Technology:

- Matplotlib
- Seaborn

Requirements:

- Generate charts using Pandas DataFrames.
- Validate column names.
- Validate numerical and categorical data types.
- Handle missing data.
- Handle empty datasets.
- Handle invalid chart requests.
- Avoid modifying the original DataFrame.
- Return figures in a format that Streamlit can display.
- Write unit tests for every supported chart.
- Prevent unnecessary memory usage by closing figures appropriately.

The visualization module should remain independent of Streamlit UI code.

---

# 8. REMAINING DEVELOPMENT TASKS

The following modules remain to be implemented and integrated.

## TASK 1 — Visualization Engine

STATUS: NEXT

Implement all five planned chart types.

Write tests and preserve the existing 44-test baseline.

## TASK 2 — Query Interpreter

Planned file:

src/analysis/query_interpreter.py

Purpose:

Convert natural-language analytical requests into
structured instructions.

Example user questions:

- What is the average salary?
- Show the distribution of age.
- Which column contains the most missing values?
- Show the correlation between age and salary.
- What are the top five departments?

The interpreter should identify:

- Requested operation.
- Target columns.
- Parameters.
- Expected output type.

Do not generate executable Python code from user prompts.

Use a controlled set of supported analytical operations.

## TASK 3 — Analysis Executor

Planned file:

src/analysis/analysis_executor.py

Purpose:

Execute the structured requests generated by the Query Interpreter.

Use:

- Pandas
- NumPy
- Existing EDA modules
- Visualization Engine

Security requirements:

- No unrestricted eval().
- No unrestricted exec().
- No arbitrary generated Python code.
- Validate requested columns.
- Validate operation parameters.
- Execute only supported operations.

## TASK 4 — LLM Client

Planned file:

src/llm/llm_client.py

Purpose:

Integrate LLM providers.

Supported providers:

1. Ollama
2. Gemini

The user previously used a hybrid LLM approach in earlier agents.

Try to maintain a configurable provider architecture.

Requirements:

- Read credentials from .env.
- Never hardcode API keys.
- Handle unavailable providers.
- Handle timeouts.
- Handle malformed responses.
- Keep deterministic analysis independent of LLM availability.

## TASK 5 — Insight Generator

Planned file:

src/llm/insight_generator.py

Purpose:

Generate understandable explanations based on computed
dataset statistics and analysis results.

IMPORTANT:

The LLM must explain actual results.

It must not invent:

- Dataset statistics.
- Correlations.
- Trends.
- Missing-value counts.
- Numerical findings.

Pass structured computed results to the LLM.

The agent should remain useful without an LLM.

## TASK 6 — Report Generator

Planned file:

src/reporting/report_generator.py

Purpose:

Generate a downloadable analytical report.

Expected report sections:

1. Dataset Overview
2. Dataset Statistics
3. Data Quality Findings
4. EDA Results
5. Important Observations
6. AI-Generated Explanations

HTML or Markdown is sufficient initially.

PDF generation is optional if time permits.

## TASK 7 — Analysis Pipeline

Planned file:

src/pipeline/analysis_pipeline.py

Purpose:

Connect all modules.

Expected workflow:

Data Loader
    |
Data Validator
    |
Data Profiler
    |
Data Quality Analyzer
    |
EDA Engine
    |
Visualization Engine
    |
Query Interpreter
    |
Analysis Executor
    |
Insight Generator
    |
Report Generator

The pipeline should coordinate modules without duplicating
their business logic.

## TASK 8 — Streamlit Application

Planned file:

app.py

Expected interface:

1. Application title.
2. CSV/Excel uploader.
3. Dataset preview.
4. Dataset overview.
5. Data profiling.
6. Data quality dashboard.
7. EDA dashboard.
8. Visualization dashboard.
9. Natural-language query input.
10. AI-generated explanations.
11. Downloadable report.

The interface should be polished and professional.

However, prioritize functionality over decoration.

## TASK 9 — Integration Testing

Test:

- CSV upload.
- Excel upload.
- Empty datasets.
- Missing values.
- Duplicate rows.
- Numerical analysis.
- Categorical analysis.
- Chart generation.
- Natural-language requests.
- LLM availability and fallback.
- Report generation.
- Complete application workflow.

## TASK 10 — GitHub Delivery

Before completing Agent 04:

- Complete README.md.
- Add installation instructions.
- Add screenshots.
- Document the architecture.
- Document supported functionality.
- Document LLM configuration.
- Verify requirements.txt.
- Verify .gitignore.
- Ensure .env is not committed.
- Run all tests.
- Commit changes.
- Push the project to GitHub.

---

# 9. TWO-DAY DEVELOPMENT DEADLINE

The user originally had three days but reduced the deadline
to two days as of 7 December 2026.

Plan the development accordingly.

## DAY 1 — Core Functionality

1. Visualization Engine.
2. Query Interpreter.
3. Analysis Executor.
4. LLM Client.
5. Insight Generator.
6. Run complete test suite.

## DAY 2 — Integration and Delivery

1. Report Generator.
2. Analysis Pipeline.
3. Streamlit UI.
4. End-to-end testing.
5. Bug fixes.
6. README.
7. Screenshots.
8. GitHub push.

If time becomes limited, prioritize this minimum complete workflow:

Upload CSV
    ↓
Validate Dataset
    ↓
Generate Profile
    ↓
Analyze Data Quality
    ↓
Perform EDA
    ↓
Generate Charts
    ↓
Accept Basic Analytical Questions
    ↓
Display Results
    ↓
Generate Report

An optional LLM should not prevent the core application
from working.

---

# 10. DEVELOPMENT COMMANDS

Project root:

cd C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent

Activate environment:

.\.venv\Scripts\Activate.ps1

Run complete test suite:

python -m pytest tests/ -v

Run individual tests:

python -m pytest tests/test_data_loader.py -v

python -m pytest tests/test_data_validator.py -v

python -m pytest tests/test_data_profiler.py -v

python -m pytest tests/test_data_quality.py -v

python -m pytest tests/test_eda_engine.py -v

Run application after implementation:

streamlit run app.py

Inspect project files:

Get-ChildItem -Recurse -File | Select-Object FullName

---

# 11. DEVELOPMENT RULES

Follow these rules throughout development:

1. Do not rewrite working modules unnecessarily.
2. Do not introduce unnecessary frameworks.
3. Maintain modular architecture.
4. Provide complete code for new modules.
5. Provide exact PowerShell commands.
6. Test every newly implemented module.
7. Run regression tests after integration.
8. Explain important implementation decisions briefly.
9. Never expose API keys.
10. Keep the application functional without an LLM.
11. Never execute arbitrary code generated from user prompts.
12. Maintain the development tracker after each step.
13. Do not introduce quizzes.
14. Do not claim completion without verification.

The user has a good foundation in Python and AI/ML,
so focus on practical implementation rather than
over-explaining basic Python concepts.

---

# 12. DEVELOPMENT TRACKER

Latest known project status:

COMPLETED:

[✓] Project Setup
[✓] Configuration
[✓] Data Loader — 6 Tests
[✓] Data Validator — 8 Tests
[✓] Data Profiler — 10 Tests
[✓] Data Quality Analyzer — 9 Tests
[✓] EDA Engine — 11 Tests

CURRENT:

[→] Visualization Engine

REMAINING:

[ ] Query Interpreter
[ ] Analysis Executor
[ ] LLM Client
[ ] Insight Generator
[ ] Report Generator
[ ] Analysis Pipeline
[ ] Streamlit Application
[ ] Integration Testing
[ ] README
[ ] Screenshots
[ ] GitHub Commit and Push

Latest recorded test baseline:

44 PASSED

---

# 13. FIRST ACTION IN THE NEW CHAT

Do not start implementing blindly.

First, ask the user to open PowerShell and execute:

cd C:\Users\netware\Desktop\agentic_ai\Day-04-Data-Analyst-Agent

Get-ChildItem -Recurse -File | Select-Object FullName

Then activate the virtual environment:

.\.venv\Scripts\Activate.ps1

Run:

python -m pytest tests/ -v

Verify whether the existing 44 tests still pass.

After verification, continue directly with:

VISUALIZATION ENGINE

Do not ask the user to explain Agent 04 again.

This document already contains the project objective,
technology stack, completed modules, testing baseline,
remaining modules, and deadline.

---

# 14. REQUIRED PROGRESS TRACKER FORMAT

After every meaningful development step, show:

AGENT 04 — DEVELOPMENT TRACKER

COMPLETED:
- Project Setup
- Data Loader
- Data Validator
- Data Profiler
- Data Quality Analyzer
- EDA Engine

CURRENT:
- Visualization Engine

REMAINING:
- Query Interpreter
- Analysis Executor
- LLM Client
- Insight Generator
- Report Generator
- Pipeline Integration
- Streamlit UI
- Integration Testing
- README and Screenshots
- GitHub Push

LATEST VERIFIED TESTS:
44 PASSED (baseline recorded 7 December 2026)

Update this tracker after every implementation step.

Only move a component to COMPLETED after successful
implementation and verification.

---

# 15. FINAL HANDOVER MESSAGE

Agent 04 is already partially implemented.

Five major functional modules have been completed:

1. Data Loader
2. Data Validator
3. Data Profiler
4. Data Quality Analyzer
5. Exploratory Data Analysis Engine

All 44 recorded tests passed.

The immediate next development task is:

VISUALIZATION ENGINE

The user's goal is to finish a professional,
working, GitHub-ready Data Analyst Agent within
the remaining two-day deadline.

Continue from the existing codebase.

DO NOT START FROM SCRATCH.

Let's complete Agent 04!