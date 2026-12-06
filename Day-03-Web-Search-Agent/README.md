<div align="center">

# 🔎 Nexus Web Research Agent

**Evidence-based research reports with source citations, built from live web pages.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-000000)
![Gemini](https://img.shields.io/badge/LLM-Gemini-4285F4?logo=google&logoColor=white)
![Search](https://img.shields.io/badge/Search-Tavily-7C3AED)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 📌 Overview

Nexus is an agentic web research tool. You ask a question; it searches the live web, extracts and filters pages, and writes a report where **every claim is tagged `[Source N]` and checked against the real sources**. Nothing is answered from the model's memory alone, which cuts down on hallucinated or outdated claims.

It runs **fully locally** with Ollama, or with Gemini / a hybrid setup when you want higher quality.

<!-- Add a screenshot: put an image in /screenshots and update the path below -->
<p align="center">
  <img src="screenshots/app.png" alt="Nexus Web Research Agent UI" width="850"/>
</p>

## ✨ Features

| Feature | What it does |
|---|---|
| 🌐 **Live web search** | Pulls fresh results via the Tavily API |
| 🧹 **Source filtering** | Drops blocked, empty, and low-quality pages (e.g. "One moment, please..." bot-check pages) before they reach the LLM |
| 📚 **Grounded synthesis** | The report uses only the pages retrieved for your question |
| ✅ **Citation validation** | Each `[Source N]` tag is verified against the actual source list; invalid or missing citations are caught |
| 📡 **Live progress tracking** | Step-by-step status in the UI (search → extract → synthesize → validate) |
| 🔀 **Multi-provider LLM** | Switch between Ollama (local), Gemini, or hybrid from the sidebar |
| 🎚️ **Configurable depth** | Choose how many pages to analyze |
| 🌙 **Dark UI** | Custom Streamlit theme and styling |

## 🏗️ Architecture

```
                ┌──────────────────────────────┐
 Question ───►  │        ResearchAgent         │
                └──────────────┬───────────────┘
                               │
              ┌────────────────▼────────────────┐
              │          SearchPipeline          │
              │  Tavily search → page extractor  │
              │  → source quality filter         │
              └────────────────┬────────────────┘
                               │ clean sources
              ┌────────────────▼────────────────┐
              │       ResearchSynthesizer        │
              │  LLMClient (ollama/gemini/hybrid)│
              │  → CitationValidator             │
              └────────────────┬────────────────┘
                               │
                     Cited research report
```

## 🧰 Tech Stack

- **Language:** Python
- **UI:** Streamlit
- **Search:** Tavily API
- **LLMs:** Ollama (default `qwen2.5:0.5b`), Google Gemini
- **Testing:** pytest

## 📁 Project Structure

```
Day-03-Web-Search-Agent/
├── .streamlit/
│   └── config.toml        # Dark theme
├── config/                # App/provider configuration
├── src/                   # Search pipeline, synthesizer, LLM client, validator
├── tests/                 # Unit tests
├── screenshots/           # UI screenshots
├── app.py                 # Streamlit entry point
├── test_search_smoke.py   # Search smoke test
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Getting Started

### 1. Clone

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>/Day-03-Web-Search-Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Fill in your keys:

```env
TAVILY_API_KEY=your_tavily_key
GEMINI_API_KEY=your_gemini_key   # only needed for Gemini / hybrid mode
```

Get a Tavily key at [tavily.com](https://tavily.com) and a Gemini key at [Google AI Studio](https://aistudio.google.com).

### 4. Set up Ollama (local mode)

```bash
# Install from https://ollama.com, then:
ollama pull qwen2.5:0.5b
```

### 5. Run

```bash
streamlit run app.py
```

Open **http://localhost:8501**.

> 🎨 The dark theme loads from `.streamlit/config.toml`, so keep it inside the `.streamlit` folder next to `app.py`.

## 🧭 Usage

1. Pick an **LLM provider** in the sidebar.
2. Set **Pages to analyze** (fewer pages = faster, especially on CPU-only Ollama).
3. Enter a research question, or click an example.
4. Click **Start research** and watch live progress.
5. Read the cited report and inspect the sources.

**Example questions**
- *What are the current approaches to reducing LLM hallucination?*
- *How does retrieval-augmented generation work?*
- *Latest trends in generative AI*

## ⚡ Performance Tips

- Small local models are the bottleneck on CPU-only machines. Keep **Pages to analyze** at 2-3.
- Prompts and source text are trimmed before synthesis to keep Ollama response times down.
- Use Gemini or hybrid mode for longer, higher-quality reports.

## 🧪 Testing

```bash
pytest
python test_search_smoke.py
```

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| Theme not applying (white UI) | Move `config.toml` to `.streamlit/config.toml`, check for syntax errors, restart Streamlit |
| `No source citations were found` | Increase pages to analyze, or try a more specific question |
| Slow responses | Lower page count or switch to Gemini |
| Search fails | Check `TAVILY_API_KEY` in `.env` |
| Ollama connection error | Make sure Ollama is running and the model is pulled |

## 🗺️ Roadmap

- [ ] Export reports (PDF / Markdown)
- [ ] Streaming report output
- [ ] Source credibility scoring
- [ ] Research history

## 🤝 Contributing

Issues and pull requests are welcome. Fork the repo, create a feature branch, and open a PR.

## 📄 License

Released under the MIT License. Add a `LICENSE` file to the repo root.

## 👤 Author

**Rajarshi Yadav** ([@Rajarshi-Yadav](https://github.com/Rajarshi-Yadav))

---

<div align="center">
If this project helped you, consider giving it a ⭐
</div>