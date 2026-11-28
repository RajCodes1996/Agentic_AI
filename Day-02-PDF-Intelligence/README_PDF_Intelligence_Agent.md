# 📄 PDF Intelligence Agent

> **Turn your PDFs into an interactive knowledge base.**  
> Upload a document, retrieve relevant passages, and ask questions using a locally running Retrieval-Augmented Generation (RAG) pipeline.

<p align="center">
  <strong>Local PDF Intelligence · Semantic Search · Evidence-Grounded Q&A</strong>
</p>

---

## ✨ Overview

PDF Intelligence Agent is a local AI-powered application that lets you chat with your PDF documents.

Instead of sending an entire document to a language model for every question, the application extracts the document's content, divides it into smaller chunks, converts those chunks into embeddings, and stores them in a vector database. When you ask a question, the system retrieves relevant passages and provides them to a locally running language model to generate an answer.

The application is built with **Python, Streamlit, PyMuPDF4LLM, Sentence Transformers, ChromaDB, and Ollama**.

## 🚀 Features

- **PDF upload:** Upload PDF documents directly through the Streamlit interface.
- **Structured extraction:** Extract document content as Markdown using PyMuPDF4LLM.
- **Page-aware processing:** Preserve page information so answers can point back to document sources.
- **Text chunking:** Split extracted content into manageable overlapping chunks.
- **Local embeddings:** Generate semantic embeddings with Sentence Transformers.
- **Vector database:** Persist document vectors using ChromaDB.
- **Semantic retrieval:** Retrieve relevant passages for a user's question.
- **Local LLM responses:** Generate answers using Ollama without relying on a hosted LLM API.
- **Evidence display:** Inspect the retrieved source passages, page numbers, chunk IDs, and similarity distances.
- **Conversation interface:** Ask multiple questions about the indexed document in one session.
- **Duplicate upload protection:** Use a SHA-256 document hash to avoid re-indexing the same uploaded file during the current session.
- **Typewriter-style display:** Present completed answers with a word-by-word display animation.

## 🧠 How It Works

The application follows a Retrieval-Augmented Generation workflow.

```mermaid
flowchart TD
    A[Upload PDF] --> B[PDF Extraction]
    B --> C[Structured Markdown]
    C --> D[Text Chunking]
    D --> E[Sentence Transformer Embeddings]
    E --> F[(ChromaDB)]
    G[User Question] --> H[Question / Query]
    H --> I[Semantic Retrieval]
    F --> I
    I --> J[Relevant Document Passages]
    J --> K[Ollama Local LLM]
    K --> L[Generated Answer]
    J --> M[Evidence and Source Details]
    L --> N[Streamlit Chat UI]
    M --> N
```

### Workflow explained

1. **Upload:** The user uploads a PDF through the Streamlit interface.
2. **Extract:** PyMuPDF4LLM extracts structured Markdown content from the PDF.
3. **Chunk:** The extracted page content is divided into smaller text chunks.
4. **Embed:** Sentence Transformers converts the chunks into numerical vectors.
5. **Store:** ChromaDB stores the vectors and associated document metadata.
6. **Retrieve:** A user question triggers semantic retrieval of relevant chunks.
7. **Generate:** The retrieved context is passed to the Ollama language model.
8. **Present:** Streamlit displays the answer and the supporting evidence.

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Language | Python | Application and pipeline logic |
| UI | Streamlit | Interactive web application |
| PDF extraction | PyMuPDF4LLM | Structured PDF-to-Markdown extraction |
| Embeddings | Sentence Transformers | Semantic vector representations |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | Text embeddings |
| Vector database | ChromaDB | Persistent vector storage and retrieval |
| Local LLM runtime | Ollama | Run the language model locally |
| LLM | `qwen2.5:0.5b` | Answer generation |
| Architecture | Retrieval-Augmented Generation | Ground answers in retrieved document content |

## 📁 Project Structure

The following is a representative structure. Your actual repository may contain additional modules and tests.

```text
Day-02-PDF-Intelligence/
│
├── pdf_app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── config/
│   └── ...
│
├── src/
│   ├── ingestion/
│   │   ├── pdf_extractor.py
│   │   └── chunker.py
│   │
│   ├── embeddings/
│   │   └── ...
│   │
│   ├── retrieval/
│   │   ├── vector_store.py
│   │   └── retriever.py
│   │
│   ├── llm/
│   │   └── ollama_provider.py
│   │
│   └── pipeline/
│       ├── rag_pipeline.py
│       └── rag_answer_service.py
│
├── data/
│   ├── sample.pdf
│   └── chroma_pdf_agent/
│
└── tests/
    └── ...
```

> **Note:** Keep generated vector database files and private documents out of Git unless you intentionally want to publish them. The directory tree above is illustrative; adjust it to match the files in your repository.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

Replace the repository URL with your actual GitHub repository URL.

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Install and start Ollama

Download and install Ollama from:

https://ollama.com/

Pull the model used by this project:

```bash
ollama pull qwen2.5:0.5b
```

Make sure the Ollama service is running before starting the application. Depending on your operating system, the Ollama desktop application may start the service automatically. You can also run:

```bash
ollama serve
```

If the model is already installed locally, you do not need to download it again.

### 5. Configure the model

The application defaults to:

```text
qwen2.5:0.5b
```

You can override the model using the `OLLAMA_MODEL` environment variable.

**Windows PowerShell:**

```powershell
$env:OLLAMA_MODEL="qwen2.5:0.5b"
```

**macOS / Linux:**

```bash
export OLLAMA_MODEL="qwen2.5:0.5b"
```

### 6. Run the application

From the project root:

```bash
streamlit run pdf_app.py
```

Streamlit will display a local URL, usually:

```text
http://localhost:8501
```

Open that address in your browser.

## 💬 How to Use

1. Start the application.
2. Upload a PDF document.
3. Wait for extraction, embedding generation, and indexing to finish.
4. Check the document status and indexed chunk count.
5. Enter a question in the chat input.
6. Read the generated answer.
7. Expand the evidence panel to inspect the retrieved passages and source information.
8. Ask follow-up questions about the same document.

### Example questions

- What is this PDF about?
- What are the main ideas discussed in the document?
- Explain a particular concept from the PDF.
- What does the author say about a specific topic?
- Which page contains information about a particular subject?

The quality of answers depends on the PDF's extractable content, retrieval quality, and the capabilities of the selected local language model.

## 🔒 Local-First Design

The project is designed around local components:

- PDF extraction runs in the Python application.
- Embeddings are generated using a locally available Sentence Transformers model.
- ChromaDB stores the indexed document vectors locally.
- Ollama runs the selected language model on the user's machine.

This avoids depending on a hosted LLM API for the core question-answering workflow. However, local processing does not automatically guarantee complete privacy: review your dependencies, network settings, and any optional integrations before using confidential documents.

## ⚠️ Important Notes and Limitations

- **Scanned PDFs:** Image-only PDFs may require OCR. Extraction quality depends on the OCR engine available in your environment.
- **Complex layouts:** Multi-column pages, tables, diagrams, and unusual formatting can affect extraction quality.
- **Answer accuracy:** A local language model can still misunderstand context or produce incorrect answers. Always inspect the evidence for important decisions.
- **Similarity distance:** ChromaDB's cosine distance is a retrieval signal, not a probability or a guarantee that a passage supports an answer.
- **Typewriter effect:** The current UI animates the display of a completed answer. It does not mean the model is generating live tokens to the browser.
- **Persistence:** ChromaDB data is stored locally. Manage or clear the vector database when you need to remove indexed documents.

## 🧪 Testing

If the repository includes automated tests, run them from the project root:

```bash
python -m pytest -q
```

## 🗺️ Future Improvements

Potential directions for extending the project:

- True token-by-token streaming from Ollama.
- Support for multiple PDFs in a single knowledge base.
- Document selection and collection management.
- Better table and image extraction.
- OCR configuration for scanned documents.
- Improved retrieval evaluation and reranking.
- Downloadable chat history and source reports.
- More advanced document summaries.

## 🤝 Contributing

Suggestions, bug reports, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test your changes.
5. Open a pull request with a clear description.

## 📜 License

Choose and add a license that matches how you want others to use this project. If you intend to publish it as open source, consider adding a `LICENSE` file to the repository.

## 👨‍💻 Author

**YOUR NAME**

- GitHub: https://github.com/YOUR_USERNAME

---

<p align="center">
  <strong>Built with Python, Streamlit, ChromaDB, Sentence Transformers, and Ollama.</strong>
  <br>
  Turning documents into knowledge, one question at a time. ✨
</p>
