# 📊 Agent 04 — Data Analyst Agent

### An intelligent data analysis assistant for automated data inspection, quality assessment, exploratory data analysis, visualization, and natural-language data queries.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas)
![NumPy](https://img.shields.io/badge/NumPy-Numerical%20Computing-013243?logo=numpy)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557c)
![Seaborn](https://img.shields.io/badge/Seaborn-Statistical%20Visualization-4C72B0)
![Pytest](https://img.shields.io/badge/Testing-Pytest-0A9EDC?logo=pytest)
![Status](https://img.shields.io/badge/Project-Completed-brightgreen)

---

## 📌 Project Overview

**Data Analyst Agent** is Agent 04 of my *15 Days to Build 15 AI Agents* challenge.

The objective of this project is to develop an intelligent data analysis system that simplifies the process of understanding and analyzing datasets.

Traditional data analysis often requires analysts to manually perform several repetitive operations, including:

- Loading datasets.
- Inspecting data structures.
- Identifying missing values.
- Detecting duplicate records.
- Understanding statistical distributions.
- Performing exploratory data analysis.
- Generating visualizations.
- Answering questions about dataset contents.

This project brings these operations together into a modular data analysis system.

It uses Python's data science ecosystem to automate essential analytical operations and provides a structured foundation for AI-assisted data exploration.

The goal is to reduce repetitive analysis work and make dataset exploration more efficient.

## ✨ Key Features

### 1. Automated Data Loading

Provides a dedicated data loading component for importing datasets into the analysis workflow.

Responsibilities include:

- Loading datasets into Pandas DataFrames.
- Handling supported input formats.
- Validating loaded data.
- Providing a consistent data structure for downstream analysis.

### 2. Data Validation

Automatically inspects datasets for common structural and data-related issues.

Validation capabilities include:

- Dataset structure inspection.
- Column validation.
- Data type inspection.
- Detection of missing values.
- Identification of duplicate records.
- Basic dataset consistency checks.

### 3. Data Profiling

Generates an overview of the dataset to help users understand its characteristics.

Profiling includes:

- Number of rows and columns.
- Column names.
- Data types.
- Missing value information.
- Numerical feature statistics.
- Dataset-level summaries.

### 4. Data Quality Analysis

Evaluates dataset quality by identifying common data quality problems.

The quality analysis component helps identify:

- Missing data.
- Duplicate records.
- Potential inconsistencies.
- Data quality issues that may require preprocessing.

### 5. Exploratory Data Analysis (EDA)

Provides automated exploratory analysis using statistical and analytical techniques.

The EDA engine helps investigate:

- Numerical feature distributions.
- Descriptive statistics.
- Feature-level characteristics.
- Relationships between numerical variables.
- Patterns and trends in the dataset.

### 6. Data Visualization

Supports graphical exploration of datasets through data visualization components.

The visualization layer is designed to make analytical results easier to understand through charts and plots.

Technologies include:

- Matplotlib
- Seaborn

### 7. Natural Language Query Interpretation

The query interpreter provides a structured way to translate supported natural-language analytical requests into executable data operations.

Supported analytical operations include:

| Operation | Description |
|---|---|
| Mean | Calculate the average |
| Median | Calculate the median |
| Sum | Calculate the total |
| Maximum | Find the maximum value |
| Minimum | Find the minimum value |
| Count | Count records or values |
| Top-N | Retrieve the top N records |
| Group Count | Count records by category |

The query interpreter uses structured instructions rather than unrestricted dynamic code execution.

This helps keep query processing controlled and predictable.

---

## 🏗️ System Architecture

The project follows a modular architecture in which individual components handle separate stages of the data analysis workflow.

```text
                 ┌───────────────────────────┐
                 │       Input Dataset       │
                 │       CSV / Excel         │
                 └─────────────┬─────────────┘
                               │
                               ▼
                 ┌───────────────────────────┐
                 │       Data Loader         │
                 │                           │
                 └─────────────┬─────────────┘
                               │
                               ▼
                 ┌───────────────────────────┐
                 │      Data Validator       │
                 │                           │
                 └─────────────┬─────────────┘
                               │
                               ▼
                 ┌───────────────────────────┐
                 │       Data Profiler       │
                 │                           │
                 └─────────────┬─────────────┘
                               │
                               ▼
                 ┌───────────────────────────┐
                 │    Data Quality Analyzer  │
                 │                           │
                 └─────────────┬─────────────┘
                               │
                               ▼
                 ┌───────────────────────────┐
                 │         EDA Engine        │
                 │                           │
                 └─────────────┬─────────────┘
                               │
                  ┌────────────┴────────────┐
                  │                         │
                  ▼                         ▼
       ┌────────────────────┐    ┌────────────────────┐
       │ Visualization      │    │ Query Interpreter  │
       │ Engine             │    │                    │
       └────────────────────┘    └────────────────────┘
```

*This diagram illustrates the core analytical components and their logical relationships.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computing |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Streamlit | Application interface dependency |
| Pytest | Unit and integration testing |
| OpenPyXL | Excel file support |
| python-dotenv | Environment configuration |
| Ollama | Local LLM integration dependency |
| Google GenAI | Gemini integration dependency |

## 📂 Project Structure

The following structure highlights the main confirmed modules. Additional application, configuration, and testing files may be present in the final repository.

```text
Day-04-Data-Analyst-Agent/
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
│   │   └── query_interpreter.py
│   │
│   └── ...
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_data_validator.py
│   ├── test_data_profiler.py
│   ├── test_data_quality.py
│   ├── test_eda_engine.py
│   ├── test_query_interpreter.py
│   └── ...
│
├── config/
│   └── ...
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── app.py
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.11 or later.
- Git.
- A code editor such as VS Code.

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate into the project:

```bash
cd Day-04-Data-Analyst-Agent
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

If your final implementation uses environment-based configuration, create a `.env` file using `.env.example` as a reference.

Never commit API keys or private credentials to GitHub.

### 5. Run the Application

If the final Streamlit entry point is `app.py`, launch it with:

```bash
streamlit run app.py
```

Follow the local URL displayed in your terminal.

---

## 🔄 Typical Data Analysis Workflow

The core analytical workflow follows these stages:

**Step 1 — Dataset Input**

Load a dataset into the application.

**Step 2 — Data Validation**

Inspect the dataset for structural issues and invalid or missing information.

**Step 3 — Data Profiling**

Understand the dimensions, columns, data types, and statistical characteristics.

**Step 4 — Data Quality Analysis**

Identify missing values, duplicates, and other quality concerns.

**Step 5 — Exploratory Data Analysis**

Investigate distributions, numerical statistics, and relationships between features.

**Step 6 — Visualization**

Generate visual representations to understand patterns and trends.

**Step 7 — Natural Language Queries**

Ask supported analytical questions about the dataset using the query interpreter.

---

## 🧪 Testing

The project uses **Pytest** for testing individual analytical components and validating their behavior.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

### Verified Development Test Checkpoint

During development, the following complete test checkpoint was recorded:

```text
44 passed in 5.21s
```

This checkpoint covered the data loading, validation, profiling, quality analysis, EDA, and related components implemented at that stage.

The query interpreter was subsequently developed and tested separately.

**Before publishing, run the current complete test suite and update this section with the final result.**

## 🧠 Engineering Concepts Demonstrated

This project demonstrates practical implementation of:

- Modular Python architecture.
- Object-oriented programming.
- Data engineering fundamentals.
- Pandas DataFrame operations.
- Data validation.
- Data profiling.
- Data quality assessment.
- Exploratory data analysis.
- Descriptive statistics.
- Data visualization.
- Natural-language query interpretation.
- Structured analytical operations.
- Unit and integration testing.
- Safe query execution design.

## 🔮 Future Improvements

Potential future enhancements include:

- More advanced natural-language data analysis.
- Automated machine learning preprocessing recommendations.
- Intelligent feature selection.
- Anomaly detection.
- Automated insight generation.
- Correlation and feature relationship analysis.
- Downloadable analytical reports.
- More visualization options.
- Support for additional data formats.
- Advanced statistical analysis.

## 🎯 Project Goal

The objective of the Data Analyst Agent is to demonstrate how an AI-assisted system can automate repetitive data analysis tasks and make dataset exploration more accessible.

By combining Python's data science ecosystem with modular analytical components and natural-language query interpretation, the project provides a foundation for building more intelligent data analysis workflows.

It also demonstrates an important principle of AI engineering: combining deterministic analytical operations with AI capabilities to create reliable and useful applications.

## 👨‍💻 Author

**RajRishi Yadav**

AI/ML Developer | Python | Machine Learning | Generative AI | AI Agents

### 15 Days — 15 AI Agents Challenge

Agent 04 of my personal AI engineering portfolio challenge.

---

⭐ If you find this project interesting, consider giving the repository a star!