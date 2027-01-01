import hashlib
import os
import tempfile
import time
import uuid
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from config import settings
from src.ingestion.pdf_extractor import PDFExtractor
from src.llm.provider_factory import create_llm_provider
from src.pipeline import RAGPipeline


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="PDF Intelligence | AI Workspace",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# CUSTOM STYLING (COMPLETE DARK THEME + WHITE TEXT)
# ==================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #0b1020;
        --panel: #121a2d;
        --panel-soft: #172238;
        --border: rgba(148, 163, 184, 0.22);
        --muted: #cbd5e1;
        --text: #ffffff;
        --accent: #7c9cff;
        --accent-2: #43d9bd;
    }

    /* Global App & Text Overrides */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background:
            radial-gradient(circle at 12% 0%, rgba(83, 112, 220, 0.16), transparent 28rem),
            radial-gradient(circle at 90% 8%, rgba(38, 190, 169, 0.10), transparent 24rem),
            var(--bg) !important;
        color: #ffffff !important;
        font-family: 'DM Sans', sans-serif;
    }

    /* Force white text across standard Streamlit markdown & labels */
    p, span, label, li, div, small, .stMarkdown, [data-testid="stCaptionContainer"] {
        color: #ffffff !important;
    }

    [data-testid="stCaptionContainer"] {
        opacity: 0.85;
    }

    /* Top Header */
    [data-testid="stHeader"] {
        background: rgba(11, 16, 32, 0.88) !important;
        color: #ffffff !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111a2d 0%, #0e1627 100%) !important;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.4rem;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* BaseWeb Selectbox (LLM provider) — closed control */
    [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div,
    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
    [data-testid="stSelectbox"] [data-baseweb="select"] span,
    [data-testid="stSelectbox"] [data-baseweb="select"] input {
        background-color: #172238 !important;
        background: #172238 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: rgba(124, 156, 255, 0.38) !important;
        border-radius: 10px !important;
    }

    [data-testid="stSelectbox"] [data-baseweb="select"] svg,
    [data-testid="stSelectbox"] [data-baseweb="select"] svg * {
        fill: #ffffff !important;
        color: #ffffff !important;
    }

    /* BaseWeb Popover & Menu — opened dropdown list (renders in portal) */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[data-baseweb="menu"],
    div[role="listbox"],
    ul[role="listbox"] {
        background-color: #172238 !important;
        background: #172238 !important;
        border: 1px solid rgba(124, 156, 255, 0.38) !important;
        border-radius: 10px !important;
    }

    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li *,
    div[role="option"],
    div[role="option"] *,
    li[role="option"],
    li[role="option"] * {
        background-color: #172238 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    ul[data-baseweb="menu"] li:hover,
    ul[data-baseweb="menu"] li:hover *,
    div[role="option"]:hover,
    div[role="option"]:hover *,
    li[role="option"]:hover,
    li[role="option"]:hover *,
    li[aria-selected="true"],
    li[aria-selected="true"] * {
        background-color: #243556 !important;
        color: #9fb6ff !important;
        -webkit-text-fill-color: #9fb6ff !important;
    }

    /* Sidebar & Main Text Inputs */
    [data-testid="stTextInput"] input {
        background-color: #172238 !important;
        color: #ffffff !important;
        border: 1px solid rgba(124, 156, 255, 0.35) !important;
        border-radius: 10px !important;
        caret-color: #ffffff !important;
    }

    [data-testid="stTextInput"] input:focus {
        border-color: #7c9cff !important;
        box-shadow: 0 0 0 1px #7c9cff !important;
    }

    /* Bottom Chat Input Container */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stChatInput"] {
        background-color: #0b1020 !important;
        background: #0b1020 !important;
    }

    [data-testid="stChatInput"] > div {
        background-color: #151f36 !important;
        border: 1px solid rgba(124, 156, 255, 0.4) !important;
        border-radius: 14px !important;
    }

    [data-testid="stChatInput"] textarea {
        background-color: transparent !important;
        color: #ffffff !important;
        caret-color: #ffffff !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #94a3b8 !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInputSubmitButton"] {
        background-color: #607ee8 !important;
        color: #ffffff !important;
        border-radius: 10px !important;
    }

    [data-testid="stChatInputSubmitButton"] svg {
        fill: #ffffff !important;
    }

    /* Chat Messages */
    [data-testid="stChatMessage"] {
        border: 1px solid var(--border) !important;
        border-radius: 17px !important;
        background: rgba(19, 29, 48, 0.85) !important;
        padding: 0.95rem 1.1rem !important;
        margin-bottom: 0.75rem !important;
    }

    [data-testid="stChatMessage"] * {
        color: #ffffff !important;
    }

    /* File Uploader & Uploaded File Box */
    [data-testid="stFileUploader"] {
        border: 1px dashed rgba(124, 156, 255, 0.48) !important;
        border-radius: 17px !important;
        padding: 0.65rem !important;
        background: rgba(22, 34, 56, 0.65) !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background-color: #121c30 !important;
        color: #ffffff !important;
        border-radius: 12px !important;
    }

    [data-testid="stFileUploaderDropzone"] button {
        background-color: #1e2d4a !important;
        color: #ffffff !important;
        border: 1px solid rgba(124, 156, 255, 0.45) !important;
        border-radius: 9px !important;
    }

    [data-testid="stFileUploader"] > div > div:not([data-testid="stFileUploaderDropzone"]),
    [data-testid="stFileUploader"] > div > div:not([data-testid="stFileUploaderDropzone"]) *,
    [data-testid="stFileUploaderFile"],
    [data-testid="stFileUploaderFile"] *,
    [data-testid="stFileUploaderFileName"],
    [data-testid="stFileUploaderFileSize"],
    [data-testid="stFileUploaderDeleteBtn"],
    [data-testid="stFileUploaderDeleteBtn"] * {
        background-color: #18253f !important;
        background: #18253f !important;
        color: #ffffff !important;
        border-color: rgba(124, 156, 255, 0.25) !important;
    }

    [data-testid="stFileUploader"] svg,
    [data-testid="stFileUploader"] svg * {
        fill: #ffffff !important;
        color: #ffffff !important;
        background: transparent !important;
        background-color: transparent !important;
    }

    /* Toast / Upload Success Alert */
    [data-testid="stToast"],
    [data-testid="stToast"] > div,
    [data-testid="stToastMessage"] {
        background-color: #152038 !important;
        background: #152038 !important;
        color: #ffffff !important;
        border: 1px solid rgba(67, 217, 189, 0.45) !important;
        border-radius: 14px !important;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45) !important;
    }

    [data-testid="stToast"] *,
    [data-testid="stToast"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
        background-color: transparent !important;
    }

    /* Custom Progress Card & Bar */
    .progress-card {
        background: linear-gradient(145deg, rgba(22, 34, 58, 0.95), rgba(14, 23, 41, 0.95));
        border: 1px solid rgba(124, 156, 255, 0.3);
        border-radius: 16px;
        padding: 1rem 1.2rem;
        margin: 0.85rem 0 0.5rem 0;
    }

    .progress-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.55rem;
        font-size: 0.9rem;
        font-weight: 600;
        color: #ffffff !important;
    }

    .progress-badge {
        background: rgba(67, 217, 189, 0.16);
        border: 1px solid rgba(67, 217, 189, 0.4);
        color: #7ef2dc !important;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
    }

    [data-testid="stProgressBar"] > div > div {
        background-color: #1e2d4a !important;
        border-radius: 999px !important;
        height: 10px !important;
    }

    [data-testid="stProgressBar"] > div > div > div {
        background: linear-gradient(90deg, #607ee8 0%, #43d9bd 100%) !important;
        border-radius: 999px !important;
        transition: width 0.25s ease !important;
    }

    /* Expander Container, Sticky Header & Body */
    [data-testid="stExpander"],
    [data-testid="stExpander"] > details,
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary > div,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"],
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] > div {
        background-color: #121c30 !important;
        background: #121c30 !important;
        color: #ffffff !important;
        border-color: rgba(148, 163, 184, 0.22) !important;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--border) !important;
        border-radius: 13px !important;
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        position: sticky;
        top: 0;
        z-index: 5;
        background-color: #17233b !important;
        background: #17233b !important;
        border-bottom: 1px solid rgba(148, 163, 184, 0.2) !important;
    }

    [data-testid="stExpander"] summary *,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] * {
        color: #ffffff !important;
        background-color: transparent !important;
    }

    /* Status Widget */
    div[data-testid="stStatusWidget"] {
        border: 1px solid var(--border) !important;
        border-radius: 13px !important;
        background: rgba(18, 28, 47, 0.85) !important;
        color: #ffffff !important;
    }

    /* Headings & Custom Cards */
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -0.035em;
        color: #ffffff !important;
    }

    .hero {
        padding: 1.7rem 1.8rem;
        border: 1px solid var(--border);
        border-radius: 22px;
        background: linear-gradient(120deg, rgba(35, 52, 88, 0.92), rgba(19, 35, 54, 0.92));
        box-shadow: 0 18px 55px rgba(0, 0, 0, 0.25);
        margin: 0.4rem 0 1.5rem 0;
    }

    .hero-kicker {
        color: #9fb6ff !important;
        text-transform: uppercase;
        letter-spacing: 0.16em;
        font-size: 0.72rem;
        font-weight: 700;
        margin-bottom: 0.65rem;
    }

    .hero-title {
        color: #ffffff !important;
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2rem, 4vw, 3.1rem);
        font-weight: 700;
        line-height: 1.08;
        margin: 0;
    }

    .hero-copy {
        color: #e2e8f0 !important;
        font-size: 1rem;
        margin-top: 0.75rem;
        max-width: 760px;
        line-height: 1.65;
    }

    .section-kicker {
        color: #9fb6ff !important;
        text-transform: uppercase;
        letter-spacing: 0.13em;
        font-size: 0.7rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }

    .section-title {
        font-family: 'Space Grotesk', sans-serif;
        color: #ffffff !important;
        font-size: 1.45rem;
        font-weight: 600;
        margin-bottom: 0.8rem;
    }

    .metric-card {
        background: linear-gradient(145deg, rgba(25, 38, 62, 0.96), rgba(17, 27, 46, 0.96));
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 1rem 1.1rem;
        min-height: 108px;
    }

    .metric-label {
        color: #cbd5e1 !important;
        font-size: 0.78rem;
        font-weight: 600;
        margin-bottom: 0.45rem;
    }

    .metric-value {
        color: #ffffff !important;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.65rem;
        font-weight: 700;
    }

    .document-pill {
        display: inline-block;
        padding: 0.55rem 0.85rem;
        border-radius: 999px;
        color: #ffffff !important;
        background: rgba(44, 190, 164, 0.16);
        border: 1px solid rgba(67, 217, 189, 0.35);
        font-size: 0.82rem;
        overflow-wrap: anywhere;
    }

    .stButton > button {
        border-radius: 11px;
        border: 1px solid rgba(124, 156, 255, 0.35);
        background: linear-gradient(110deg, #607ee8, #4d68c9);
        color: #ffffff !important;
        font-weight: 650;
        transition: all 0.18s ease;
    }

    .stButton > button:hover {
        border-color: #9bb2ff;
        box-shadow: 0 5px 22px rgba(93, 125, 229, 0.25);
        transform: translateY(-1px);
    }

    .empty-state {
        text-align: center;
        padding: 2.2rem 1.2rem;
        border: 1px dashed var(--border);
        border-radius: 18px;
        background: rgba(18, 28, 47, 0.65);
        color: #ffffff !important;
    }

    .empty-icon {
        font-size: 2rem;
        margin-bottom: 0.6rem;
    }

    .footer {
        color: #cbd5e1 !important;
        text-align: center;
        font-size: 0.78rem;
        padding: 1.2rem 0 0.5rem 0;
    }

    hr {
        border-color: rgba(148, 163, 184, 0.18) !important;
    }
</style>
    """,
    unsafe_allow_html=True,
)

components.html(
    """
    <script>
    (function() {
        const doc = window.parent.document;
        const fixWhiteBoxes = () => {
            const targets = doc.querySelectorAll('[data-testid="stFileUploader"], [data-testid="stToast"]');
            targets.forEach(container => {
                container.querySelectorAll('*').forEach(el => {
                    const bg = window.getComputedStyle(el).backgroundColor;
                    if (bg === 'rgb(255, 255, 255)' || bg === 'rgba(255, 255, 255, 1)') {
                        el.style.setProperty('background-color', '#18253f', 'important');
                        el.style.setProperty('background', '#18253f', 'important');
                        el.style.setProperty('color', '#ffffff', 'important');
                    }
                });
            });
        };
        fixWhiteBoxes();
        const observer = new MutationObserver(fixWhiteBoxes);
        observer.observe(doc.body, { childList: true, subtree: true });
    })();
    </script>
    """,
    height=0,
)


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "pipeline": None,
    "document_name": None,
    "document_hash": None,
    "messages": [],
    "uploader_key": 0,
    "indexed_chunks": 0,
    # Separate vector collection per visitor, so PDFs are never mixed.
    "session_id": uuid.uuid4().hex,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# HELPERS
# ==================================================

def typewriter_stream(text: str):
    """Display a completed answer with a word-by-word typewriter effect."""
    words = text.split(" ")
    for index, word in enumerate(words):
        yield word if index == 0 else f" {word}"
        time.sleep(0.018)


def render_evidence(sources, expanded=False):
    """Render the source passages returned by the RAG pipeline."""
    if not sources:
        return

    with st.expander(
        f"📚  Evidence used · {len(sources)} source(s)",
        expanded=expanded,
    ):
        for index, source in enumerate(sources, start=1):
            page = source.get("page_number", "Unknown")
            chunk = source.get("chunk_id", "Unknown")
            distance = source.get("distance")

            st.markdown(f"**Source {index} · Page {page} · Chunk {chunk}**")

            if distance is not None:
                st.caption(
                    f"Cosine distance: {distance:.4f} "
                    "· Lower generally means more similar"
                )

            st.markdown(source.get("text", "_No source text available._"))
            if index < len(sources):
                st.divider()


def update_progress(status_slot, bar_slot, step_text: str, pct: int):
    """Update the dark progress card and progress bar cleanly."""
    pct = max(0, min(100, pct))
    status_slot.markdown(
        f"""
        <div class="progress-card">
            <div class="progress-header">
                <span>⚡ {step_text}</span>
                <span class="progress-badge">{pct}%</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    bar_slot.progress(pct)


def clear_document():
    st.session_state.pipeline = None
    st.session_state.document_name = None
    st.session_state.document_hash = None
    st.session_state.messages = []
    st.session_state.indexed_chunks = 0
    st.session_state.uploader_key += 1


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:
    st.markdown("## ⚙️ Workspace")
    st.caption("Configure your PDF assistant.")

    # Cloud hosts have no Ollama server, so only Groq is offered there.
    on_cloud = bool(os.getenv("VERCEL") or os.getenv("RENDER"))
    providers = ["groq"] if on_cloud else ["ollama", "groq"]
    provider_name = st.selectbox(
        "LLM provider",
        providers,
        format_func={"ollama": "Ollama · Local", "groq": "Groq · Cloud"}.get,
    )

    if provider_name == "ollama":
        model_default = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
    else:
        model_default = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    model_name = st.text_input("Model", value=model_default, key=f"model_{provider_name}")

    st.divider()
    st.markdown("### 🧩 Retrieval settings")
    st.caption(f"Chunk size · **{settings.chunk_size}**")
    st.caption(f"Chunk overlap · **{settings.chunk_overlap}**")

    st.divider()
    st.markdown("### 🔌 Stack")
    st.caption("🧠 Ollama or Groq · LLM")
    st.caption("🔎 Sentence Transformers · Embeddings")
    st.caption("🗃️ ChromaDB · Vector database")

    st.divider()
    if st.button("🗑️ Clear current document", use_container_width=True):
        clear_document()
        st.rerun()

    if provider_name == "groq":
        st.caption("Retrieved passages and questions are sent to Groq.")
    elif not on_cloud:
        st.caption("Your PDF processing and retrieval run locally.")


# ==================================================
# HERO
# ==================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Your private document workspace</div>
        <div class="hero-title"><i>Talk 2 PDF Agent</i><span>📂</span></div>
        <div class="hero-copy">
            Turn static documents into searchable knowledge.
            Upload a PDF, retrieve relevant passages, and ask questions
            with answers grounded in your document. <i><b>Developed by @ Rajarshi Yadav</b>
            </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# UPLOAD AND INDEX
# ==================================================

st.markdown('<div class="section-kicker">01 / Source document</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">Bring your document</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drop a PDF here or browse your computer",
    type=["pdf"],
    key=f"pdf_upload_{st.session_state.uploader_key}",
    help="Upload a PDF to extract, index, and ask questions about its contents.",
)

if uploaded_file is not None:
    pdf_bytes = uploaded_file.getvalue()
    current_hash = hashlib.sha256(pdf_bytes).hexdigest()

    if current_hash != st.session_state.document_hash:
        progress_header_slot = st.empty()
        progress_bar_slot = st.empty()

        try:
            update_progress(
                progress_header_slot,
                progress_bar_slot,
                "Writing temporary PDF & extracting text...",
                15,
            )

            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False,
            ) as temp_file:
                temp_file.write(pdf_bytes)
                temp_path = Path(temp_file.name)

            try:
                pages = PDFExtractor().extract_text(temp_path)
            finally:
                temp_path.unlink(missing_ok=True)

            if not pages:
                raise ValueError("No readable text was extracted from this PDF.")

            update_progress(
                progress_header_slot,
                progress_bar_slot,
                f"Extracted {len(pages)} page(s) · Initializing LLM & vector store...",
                45,
            )

            llm = create_llm_provider(provider_name, model_name=model_name)

            pipeline = RAGPipeline(
                llm=llm,
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
                persist_directory="/tmp/chroma" if on_cloud else "data/chroma_pdf_agent",
                collection_name=f"pdf_{st.session_state.session_id}",
            )

            update_progress(
                progress_header_slot,
                progress_bar_slot,
                "Chunking text, generating embeddings & indexing into ChromaDB...",
                75,
            )

            chunk_count = pipeline.index(
                pages,
                source_name=uploaded_file.name,
            )

            if chunk_count == 0:
                raise ValueError(
                    "No text chunks could be created from this PDF."
                )

            update_progress(
                progress_header_slot,
                progress_bar_slot,
                f"Indexed {chunk_count} chunk(s) · Ready to query!",
                100,
            )
            time.sleep(0.35)

            st.session_state.pipeline = pipeline
            st.session_state.document_name = uploaded_file.name
            st.session_state.document_hash = current_hash
            st.session_state.indexed_chunks = chunk_count
            st.session_state.messages = []

            progress_header_slot.empty()
            progress_bar_slot.empty()

            st.toast(f"Indexed {chunk_count} chunks successfully!", icon="✅")

        except Exception as exc:
            progress_header_slot.empty()
            progress_bar_slot.empty()
            st.error(f"Document processing failed: {exc}")


# ==================================================
# DOCUMENT OVERVIEW
# ==================================================

if st.session_state.pipeline is not None:
    st.markdown("---")
    st.markdown('<div class="section-kicker">02 / Knowledge base</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Your document is ready</div>', unsafe_allow_html=True)

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">INDEXED CHUNKS</div>
                <div class="metric-value">{st.session_state.indexed_chunks}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with metric2:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-label">DOCUMENT STATUS</div>
                <div class="metric-value" style="font-size:1.35rem;">Ready ✓</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with metric3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">AI MODEL</div>
                <div class="metric-value" style="font-size:1.15rem;">{model_name}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div style="margin-top:1rem;"><span class="document-pill">📄 {st.session_state.document_name}</span></div>',
        unsafe_allow_html=True,
    )


# ==================================================
# CHAT
# ==================================================

if st.session_state.pipeline is not None:
    st.markdown("---")
    st.markdown('<div class="section-kicker">03 / Ask your document</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Start a conversation</div>', unsafe_allow_html=True)
    st.caption("Ask a question. The agent will search your document and show the evidence it used.")

    if not st.session_state.messages:
        st.markdown(
            """
            <div class="empty-state">
                <div class="empty-icon">✧</div>
                <strong>Your document is ready for questions.</strong><br>
                Try asking about its main ideas, key terms, or specific details.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Replay conversation history.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                render_evidence(message.get("sources", []), expanded=False)

    question = st.chat_input("Ask anything about your PDF...")

    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        try:
            with st.chat_message("assistant"):
                with st.spinner("Searching your document and preparing an answer..."):
                    st.session_state.pipeline.llm = create_llm_provider(
                        provider_name, model_name=model_name
                    )

                    answer, sources = st.session_state.pipeline.answer(
                        question,
                        k=4,
                    )

                st.write_stream(typewriter_stream(answer))
                render_evidence(sources, expanded=True)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                }
            )

        except Exception as exc:
            st.error(f"Answer generation failed: {exc}")

else:
    st.markdown(
        """
        <div class="empty-state">
            <div class="empty-icon">📂</div>
            <strong>Your workspace is waiting for a PDF.</strong><br>
            Upload a document above to build its searchable knowledge base.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <div class="footer">
        PDF Intelligence Agent · Streamlit · ChromaDB · Ollama / Groq · Retrieval-Augmented Generation
        <br>Document intelligence, local or in the cloud.
    </div>
    """,
    unsafe_allow_html=True,
)