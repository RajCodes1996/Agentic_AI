import hashlib
from pathlib import Path
from numbers import Number

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from config.settings import (
    APP_NAME,
    APP_VERSION,
    MAX_UPLOAD_SIZE_MB,
)
from src.pipeline.analysis_pipeline import AnalysisPipeline


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# PREMIUM UI STYLING
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

    :root {
        --accent: #8B5CF6;
        --accent-light: #A78BFA;
        --surface: #171923;
        --surface-light: #202332;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: #F8FAFC;
    }

    /* FIX #2: Kill the bright white Streamlit top header & toolbar */
    header[data-testid="stHeader"] {
        background: rgba(13, 15, 23, 0.85) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #7C3AED, #38BDF8, #8B5CF6) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(
                circle at 12% 0%,
                rgba(124, 58, 237, 0.14),
                transparent 34%
            ),
            radial-gradient(
                circle at 88% 12%,
                rgba(56, 189, 248, 0.08),
                transparent 30%
            ),
            #0D0F17;
    }

    .block-container {
        max-width: 1480px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar & High-Contrast Sidebar Typography */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #121521 0%, #0E1019 100%) !important;
        border-right: 1px solid var(--border);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #F1F5F9 !important;
    }

    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
        color: #94A3B8 !important;
    }

    /* FIX #1: Dark Sleek File Uploader Dropzone */
    section[data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(145deg, #191D2E 0%, #141724 100%) !important;
        border: 1.5px dashed rgba(139, 92, 246, 0.45) !important;
        border-radius: 14px !important;
        padding: 1rem 0.85rem !important;
        transition: all 0.2s ease;
    }

    section[data-testid="stFileUploaderDropzone"]:hover {
        border-color: #A78BFA !important;
        background: linear-gradient(145deg, #1F2438 0%, #171B2B 100%) !important;
        box-shadow: 0 0 20px rgba(139, 92, 246, 0.16);
    }

    section[data-testid="stFileUploaderDropzone"] span,
    section[data-testid="stFileUploaderDropzone"] small,
    section[data-testid="stFileUploaderDropzone"] div {
        color: #CBD5E1 !important;
    }

    section[data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(135deg, #7C3AED, #5B4BE8) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.35rem 0.9rem !important;
    }

    /* Uploaded file pill styling */
    div[data-testid="stFileUploaderFile"] {
        background-color: #1A1E2E !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        border-radius: 10px !important;
        padding: 0.4rem 0.6rem !important;
    }

    div[data-testid="stFileUploaderFile"] * {
        color: #E2E8F0 !important;
    }

    /* Header */
    .brand-header {
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 6px;
    }

    .brand-icon {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 50px;
        height: 50px;
        border-radius: 15px;
        background: linear-gradient(135deg, #7C3AED, #4F46E5);
        font-size: 24px;
        box-shadow: 0 8px 30px rgba(124, 58, 237, 0.35);
    }

    .brand-title {
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.8px;
        color: #F8FAFC;
        margin: 0;
    }

    .brand-subtitle {
        color: #94A3B8;
        font-size: 0.94rem;
        margin-top: 4px;
        margin-bottom: 24px;
    }

    .eyebrow {
        color: #A78BFA;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .page-heading {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.7px;
        color: #F8FAFC;
        margin-bottom: 5px;
    }

    .page-description {
        color: var(--muted);
        font-size: 0.94rem;
        margin-bottom: 1.5rem;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            rgba(30, 34, 49, 0.95),
            rgba(22, 25, 37, 0.95)
        );
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 18px 18px 15px 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
    }

    div[data-testid="stMetricLabel"] {
        color: #A5AEC0 !important;
        font-size: 0.82rem;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.65rem;
        font-weight: 700;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: rgba(25, 28, 41, 0.9);
        padding: 7px;
        border: 1px solid var(--border);
        border-radius: 14px;
        flex-wrap: wrap;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        color: #94A3B8;
        font-weight: 600;
        padding: 9px 14px;
        transition: all 0.2s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #F8FAFC;
        background: rgba(139, 92, 246, 0.1);
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.28), rgba(79, 70, 229, 0.28)) !important;
        color: #DDD6FE !important;
        border: 1px solid rgba(139, 92, 246, 0.4) !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 650;
        background-color: #1B1E2E;
        color: #E2E8F0;
        border: 1px solid var(--border);
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #7C3AED, #5B4BE8) !important;
        border: 1px solid rgba(167, 139, 250, 0.4) !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 20px rgba(124, 58, 237, 0.32);
    }

    .stButton > button:hover {
        border-color: #8B5CF6;
        color: #DDD6FE;
        transform: translateY(-1px);
    }

    /* Feature Cards */
    .feature-card {
        background: linear-gradient(
            145deg,
            rgba(30, 34, 49, 0.96),
            rgba(20, 23, 34, 0.96)
        );
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 22px;
        min-height: 175px;
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .feature-card:hover {
        transform: translateY(-3px);
        border-color: rgba(139, 92, 246, 0.45);
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35), 0 0 18px rgba(139, 92, 246, 0.12);
    }

    .feature-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 42px;
        height: 42px;
        border-radius: 11px;
        background: rgba(139, 92, 246, 0.14);
        border: 1px solid rgba(139, 92, 246, 0.28);
        font-size: 1.35rem;
        margin-bottom: 14px;
    }

    .feature-title {
        font-size: 1.04rem;
        font-weight: 750;
        color: #F8FAFC;
        margin-bottom: 7px;
    }

    .feature-description {
        font-size: 0.87rem;
        color: #94A3B8;
        line-height: 1.6;
    }

    .hero-card {
        background:
            radial-gradient(
                circle at 90% 10%,
                rgba(139, 92, 246, 0.25),
                transparent 38%
            ),
            linear-gradient(135deg, #1B1D2B, #151722);
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-left: 4px solid #8B5CF6;
        border-radius: 18px;
        padding: 28px 30px;
        margin: 12px 0 26px 0;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    }

    .hero-title {
        color: #F8FAFC;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -1px;
        margin-bottom: 10px;
        line-height: 1.2;
    }

    .hero-text {
        color: #CBD5E1;
        font-size: 0.98rem;
        line-height: 1.7;
        max-width: 720px;
    }

    .status-pill {
        display: inline-block;
        border: 1px solid rgba(139, 92, 246, 0.4);
        background: rgba(139, 92, 246, 0.15);
        color: #DDD6FE;
        border-radius: 30px;
        padding: 5px 13px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        font-weight: 600;
        margin-bottom: 14px;
    }

    .insight-card {
        background: linear-gradient(
            145deg,
            rgba(30, 34, 49, 0.95),
            rgba(22, 25, 37, 0.95)
        );
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 19px;
        margin-bottom: 12px;
    }

    .insight-label {
        color: #A78BFA;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .insight-body {
        color: #E2E8F0;
        font-size: 0.91rem;
        line-height: 1.65;
    }

    .tech-badge {
        display: inline-block;
        background: #1A1E2E;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 6px;
        padding: 3px 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .developer-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.82rem;
        line-height: 1.9;
        padding-top: 16px;
    }

    div[data-testid="stChatMessage"] {
        background: rgba(27, 30, 44, 0.85);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 12px;
    }

    div[data-testid="stExpander"] {
        background-color: #141724;
        border: 1px solid var(--border);
        border-radius: 12px;
    }

    hr {
        border-color: var(--border) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "pipeline": None,
    "analysis_result": None,
    "uploaded_file_hash": None,
    "query_messages": [],
    "pending_query": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.pipeline is None:
    st.session_state.pipeline = AnalysisPipeline()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def format_number(value):
    """Format numerical values for display."""
    if isinstance(value, Number):
        try:
            if pd.isna(value):
                return "N/A"
        except (TypeError, ValueError):
            pass

        if isinstance(value, float):
            return f"{value:,.2f}"

        return f"{value:,}"

    return str(value)


def display_dictionary_table(data, index_name="Column"):
    """Display dictionary data as a readable table."""
    if not data:
        st.info("No information available.")
        return

    table = pd.DataFrame.from_dict(data, orient="index")
    table.index.name = index_name

    st.dataframe(
        table,
        use_container_width=True,
    )


def display_chart(figure):
    """Render and close a Matplotlib figure."""
    if figure is not None:
        st.pyplot(figure, use_container_width=True)
        plt.close(figure)


def get_numeric_columns(dataframe):
    """Get numerical columns."""
    return dataframe.select_dtypes(include="number").columns.tolist()


def page_intro(eyebrow, heading, description):
    """Render a consistent section heading."""
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <div class="page-heading">{heading}</div>
        <div class="page-description">{description}</div>
        """,
        unsafe_allow_html=True,
    )


def make_query_answer(execution):
    """Build a readable answer from deterministic query results."""
    if execution.get("status") != "success":
        return execution.get(
            "message",
            "I could not execute that query.",
        )

    operation = execution.get("operation")
    column = execution.get("column")
    value = execution.get("result")

    if operation == "max":
        return (
            f"The highest value in **{column}** is "
            f"**{format_number(value)}**."
        )

    if operation == "min":
        return (
            f"The lowest value in **{column}** is "
            f"**{format_number(value)}**."
        )

    if operation == "mean":
        return (
            f"The average value of **{column}** is "
            f"**{format_number(value)}**."
        )

    if operation == "median":
        return (
            f"The median value of **{column}** is "
            f"**{format_number(value)}**."
        )

    if operation == "sum":
        return (
            f"The total of **{column}** is "
            f"**{format_number(value)}**."
        )

    if operation == "dataset_info":
        if execution.get("column") == "column_names":
            return "Here are the column names in your dataset."
        return (
            f"Your dataset has **{format_number(value)}** "
            f"{execution.get('column')}."
        )

    if operation == "count":
        return (
            f"There are **{format_number(value)}** "
            f"non-missing values in **{column}**."
        )

    return execution.get(
        "message",
        "Analysis completed successfully.",
    )


def execute_user_query(user_query, dataframe):
    """Run a query and prepare its display information."""
    query_result = st.session_state.pipeline.run_query(
        user_query,
        dataframe,
    )

    instructions = query_result["instructions"]
    execution = query_result["execution"]

    answer = make_query_answer(execution)

    records = execution.get("matched_records")

    if (
        records is None
        and execution.get("status") == "success"
        and execution.get("operation") in {"max", "min"}
    ):
        column = execution.get("column")

        if column in dataframe.columns:
            value = execution.get("result")
            records = dataframe.loc[
                dataframe[column].eq(value)
            ].copy()

    result = execution.get("result")

    return {
        "answer": answer,
        "instructions": instructions,
        "execution": execution,
        "records": records,
        "table_result": (
            result if isinstance(result, pd.DataFrame) else None
        ),
    }


def render_query_result(message):
    """Render detailed information attached to a query response."""
    instructions = message.get("instructions", {})
    execution = message.get("execution", {})
    records = message.get("records")
    table_result = message.get("table_result")

    with st.expander("View query interpretation"):
        st.json(instructions)

    with st.expander("View execution details"):
        st.json(
            {
                "status": execution.get("status"),
                "operation": execution.get("operation"),
                "column": execution.get("column"),
                "message": execution.get("message"),
            }
        )

    if isinstance(records, pd.DataFrame) and not records.empty:
        st.markdown("**Matching records**")
        st.dataframe(
            records,
            use_container_width=True,
            hide_index=True,
        )

    if isinstance(table_result, pd.DataFrame):
        st.markdown("**Detailed results**")
        st.dataframe(
            table_result,
            use_container_width=True,
            hide_index=True,
        )


def render_query_chat(dataframe):
    """Display the conversational data analyst interface."""

    st.markdown(
        """
        <div class="hero-card">
            <div class="status-pill">✦ YOUR AI DATA ANALYST</div>
            <div class="hero-title">Let's talk about your data.</div>
            <div class="hero-text">
                Ask questions in natural language. Get analytical
                answers, explore matching records and understand
                what your dataset is telling you.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="status-pill">
            ● Dataset connected: {len(dataframe):,} rows ·
            {len(dataframe.columns):,} columns
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Try asking")

    suggestions = [
        "How many columns are there?",
        "How many rows are there?",
        "What are the column names?",
    ]

    numeric_columns = dataframe.select_dtypes(include="number").columns
    if len(numeric_columns) > 0:
        suggestions.append(f"What is the average {numeric_columns[0]}?")
    else:
        suggestions.append("Show the column names.")

    suggestion_columns = st.columns(4)

    for index, suggestion in enumerate(suggestions):
        with suggestion_columns[index]:
            if st.button(
                suggestion,
                key=f"query_suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.pending_query = suggestion

    st.divider()

    for message in st.session_state.query_messages:

        with st.chat_message(
            message["role"],
            avatar="✨" if message["role"] == "assistant" else "👤",
        ):
            st.markdown(message["content"])

            if message["role"] == "assistant" and message.get("details"):
                render_query_result(message["details"])

    typed_query = st.chat_input(
        "Ask something about your dataset...",
    )

    user_query = typed_query or st.session_state.pending_query

    if user_query:
        st.session_state.pending_query = None

        st.session_state.query_messages.append(
            {
                "role": "user",
                "content": user_query,
            }
        )

        with st.chat_message("user", avatar="👤"):
            st.markdown(user_query)

        with st.chat_message("assistant", avatar="✨"):

            with st.spinner("Analyzing your dataset..."):
                try:
                    query_data = execute_user_query(
                        user_query,
                        dataframe,
                    )

                    answer = query_data["answer"]

                    st.markdown(answer)

                    render_query_result(query_data)

                    st.session_state.query_messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "details": query_data,
                        }
                    )

                except Exception as error:
                    error_message = (
                        f"I couldn't process that question: {error}"
                    )

                    st.error(error_message)

                    st.session_state.query_messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                        }
                    )


# =========================================================
# HEADER
# =========================================================

st.markdown(
    f"""
    <div class="brand-header">
        <div class="brand-icon">📊</div>
        <div>
            <div class="brand-title">{APP_NAME}</div>
            <div style="color:#A78BFA;font-size:0.76rem;font-family:'JetBrains Mono',monospace;font-weight:600;">
                INTELLIGENCE WORKSPACE · VERSION {APP_VERSION}
            </div>
        </div>
    </div>
    <div class="brand-subtitle">
        Turn raw data into clarity, insights and intelligent decisions developed by @Rajarshi-Yadav
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## ✦ Workspace")
    st.caption("Your personal data intelligence platform")

    st.divider()

    st.markdown("### 📂 Dataset")

    uploaded_file = st.file_uploader(
        "Upload your dataset",
        type=["csv", "xlsx", "xls"],
        help=f"Maximum file size: {MAX_UPLOAD_SIZE_MB} MB",
    )

    if uploaded_file is not None:
        st.success(f"Loaded: {uploaded_file.name}")

    st.divider()

    st.markdown("### ⚙️ Preferences")

    enable_ai = st.checkbox(
        "Generate AI insights",
        value=True,
        help="Uses Groq first and Ollama as fallback.",
    )

    enable_report = st.checkbox(
        "Generate HTML report",
        value=True,
    )

    st.divider()

    st.markdown("### 🖥️ System Info")
    st.markdown(
        f"""
        <div>
            <span class="tech-badge">v{APP_VERSION}</span>
            <span class="tech-badge">Groq Primary</span>
            <span class="tech-badge">Ollama Fallback</span>
            <span class="tech-badge">Max {MAX_UPLOAD_SIZE_MB}MB</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# EMPTY STATE
# =========================================================

if uploaded_file is None:

    st.session_state.analysis_result = None
    st.session_state.uploaded_file_hash = None
    st.session_state.query_messages = []
    st.session_state.pending_query = None

    st.markdown(
        """
        <div class="hero-card">
            <div class="status-pill">✦ AI-POWERED DATA ANALYTICS</div>
            <div class="hero-title">
                Your data has a story.<br>
                Let's discover it.
            </div>
            <div class="hero-text">
                Upload a dataset in the sidebar and let your AI Data Analyst
                profile columns, uncover patterns, flag data-quality issues,
                and generate executive-ready insights.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Everything you need to understand your data")

    features = [
        (
            "🔍",
            "Data profiling",
            "Explore columns, data types, statistical summaries and dataset structure.",
        ),
        (
            "🛡️",
            "Data quality",
            "Identify missing values, duplicates, constant columns and potential issues.",
        ),
        (
            "📈",
            "Exploratory analysis",
            "Discover distributions, relationships, correlations and patterns.",
        ),
        (
            "✦",
            "AI data analyst",
            "Ask questions in natural language and receive contextual analytical answers.",
        ),
        (
            "🧠",
            "AI insights",
            "Generate intelligent explanations and practical recommendations from computed results.",
        ),
        (
            "📄",
            "Analysis reports",
            "Create downloadable HTML reports containing your full analysis.",
        ),
    ]

    row1 = st.columns(3, gap="medium")
    for idx in range(3):
        icon, title, description = features[idx]
        with row1[idx]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-description">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    row2 = st.columns(3, gap="medium")
    for idx in range(3, 6):
        icon, title, description = features[idx]
        with row2[idx - 3]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-description">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# UPLOADED DATASET
# =========================================================

else:

    uploaded_bytes = uploaded_file.getvalue()

    current_file_hash = hashlib.sha256(
        uploaded_bytes
    ).hexdigest()

    if current_file_hash != st.session_state.uploaded_file_hash:

        st.session_state.analysis_result = None
        st.session_state.uploaded_file_hash = current_file_hash
        st.session_state.query_messages = []
        st.session_state.pending_query = None

    st.markdown(
        """
        <div class="eyebrow">WORKSPACE / DATASET</div>
        <div class="page-heading">Dataset workspace</div>
        <div class="page-description">
            Your dataset is ready. Run the analysis to unlock your
            complete intelligence workspace.
        </div>
        """,
        unsafe_allow_html=True,
    )

    file_col1, file_col2, file_col3 = st.columns([3, 1, 1])

    with file_col1:
        st.markdown(f"**📁 {uploaded_file.name}**")
        st.caption(
            f"{len(uploaded_bytes) / (1024 * 1024):.2f} MB"
        )

    with file_col2:
        st.markdown(
            '<div class="status-pill">● FILE READY</div>',
            unsafe_allow_html=True,
        )

    with file_col3:
        st.caption("CSV · XLSX · XLS")

    run_analysis = st.button(
        "✦  Run complete analysis",
        type="primary",
        use_container_width=True,
    )

    if run_analysis:

        try:
            with st.spinner(
                "Your data analyst is examining the dataset..."
            ):

                uploaded_file.seek(0)

                result = st.session_state.pipeline.analyze(
                    file=uploaded_file,
                    generate_insights=enable_ai,
                    generate_report=enable_report,
                )

                st.session_state.analysis_result = result
                st.session_state.query_messages = []

            st.success("Your dataset analysis is complete.")

        except Exception as error:
            st.session_state.analysis_result = None
            st.error(f"Analysis failed: {error}")

    # =====================================================
    # ANALYSIS RESULTS
    # =====================================================

    result = st.session_state.analysis_result

    if result is not None:

        dataframe = result["dataframe"]
        profile = result["profile"]
        quality = result["quality"]
        eda = result["eda"]
        insights = result.get("insights")
        report_html = result.get("report_html")

        st.divider()

        page_intro(
            "YOUR DATA AT A GLANCE",
            "Analytics overview",
            "A snapshot of the structure, size and quality of your dataset.",
        )

        metric_columns = st.columns(5)

        metrics = [
            ("Total rows", format_number(profile["total_rows"])),
            ("Total columns", format_number(profile["total_columns"])),
            (
                "Missing values",
                format_number(quality["total_missing_values"]),
            ),
            (
                "Duplicate rows",
                format_number(quality["duplicate_rows"]),
            ),
            (
                "Memory usage",
                f'{profile["memory_usage_mb"]:.2f} MB',
            ),
        ]

        for index, (label, value) in enumerate(metrics):
            with metric_columns[index]:
                st.metric(label, value)

        st.caption(
            f'● Data quality: {quality["quality_status"]}'
        )

        st.divider()

        tabs = st.tabs(
            [
                "Overview",
                "Profiling",
                "Data quality",
                "EDA",
                "Visualizations",
                "✦ Ask Your Data",
                "✦ AI Insights",
                "Reports",
            ]
        )

        # =================================================
        # TAB 1: DATA PREVIEW
        # =================================================

        with tabs[0]:

            page_intro(
                "DATA EXPLORER",
                "Dataset preview",
                "Inspect your uploaded records and understand each column.",
            )

            st.dataframe(
                dataframe.head(100),
                use_container_width=True,
                height=420,
            )

            st.caption(
                f"Showing up to 100 of {len(dataframe):,} rows."
            )

            st.markdown("#### Column information")

            column_information = pd.DataFrame(
                {
                    "Column": dataframe.columns,
                    "Data type": dataframe.dtypes.astype(str).values,
                    "Non-null values": dataframe.count().values,
                    "Missing values": dataframe.isna().sum().values,
                    "Unique values": dataframe.nunique().values,
                }
            )

            st.dataframe(
                column_information,
                use_container_width=True,
                hide_index=True,
            )

        # =================================================
        # TAB 2: PROFILING
        # =================================================

        with tabs[1]:

            page_intro(
                "UNDERSTAND YOUR DATA",
                "Data profiling",
                "Explore the statistical characteristics of your columns.",
            )

            type_col1, type_col2, type_col3 = st.columns(3)

            with type_col1:
                st.metric(
                    "Numerical columns",
                    len(profile["numerical_columns"]),
                )

            with type_col2:
                st.metric(
                    "Categorical columns",
                    len(profile["categorical_columns"]),
                )

            with type_col3:
                st.metric(
                    "Datetime columns",
                    len(profile["datetime_columns"]),
                )

            with st.expander("Numerical summary", expanded=True):
                display_dictionary_table(
                    profile["numerical_summary"]
                )

            with st.expander("Categorical summary"):
                display_dictionary_table(
                    profile["categorical_summary"]
                )

        # =================================================
        # TAB 3: DATA QUALITY
        # =================================================

        with tabs[2]:

            page_intro(
                "TRUST YOUR DATA",
                "Data quality assessment",
                "Identify missing information and potential dataset issues.",
            )

            status = str(
                quality["quality_status"]
            ).lower()

            if "good" in status or "excellent" in status:
                st.success(
                    f'Quality status: {quality["quality_status"]}'
                )
            elif "poor" in status or "critical" in status:
                st.error(
                    f'Quality status: {quality["quality_status"]}'
                )
            else:
                st.warning(
                    f'Quality status: {quality["quality_status"]}'
                )

            st.markdown("#### Missing values")

            display_dictionary_table(
                quality["missing_values"]
            )

            quality_col1, quality_col2 = st.columns(2)

            with quality_col1:
                st.markdown("#### Constant columns")
                st.write(
                    quality.get("constant_columns", [])
                    or "None detected"
                )

            with quality_col2:
                st.markdown("#### High-cardinality columns")
                st.write(
                    quality.get("high_cardinality_columns", [])
                    or "None detected"
                )

            st.markdown("#### Quality warnings")

            warnings = quality.get("warnings", [])

            if warnings:
                for warning in warnings:
                    st.warning(str(warning))
            else:
                st.success("No quality warnings reported.")

        # =================================================
        # TAB 4: EDA
        # =================================================

        with tabs[3]:

            page_intro(
                "DISCOVER PATTERNS",
                "Exploratory data analysis",
                "Understand distributions, categories and numerical relationships.",
            )

            st.markdown("#### Numerical analysis")

            display_dictionary_table(
                eda.get("numerical_analysis", {})
            )

            st.markdown("#### Categorical analysis")

            display_dictionary_table(
                eda.get("categorical_analysis", {})
            )

            st.markdown("#### Automated observations")

            eda_insights = eda.get("insights", [])

            if eda_insights:
                for observation in eda_insights:
                    st.info(str(observation))
            else:
                st.info("No automated observations available.")

            st.markdown("#### Correlation analysis")

            correlation = eda.get("correlation_analysis", {})

            if correlation:
                correlation_df = pd.DataFrame(correlation)

                st.dataframe(
                    correlation_df,
                    use_container_width=True,
                )
            else:
                st.info(
                    "Correlation analysis is unavailable for this dataset."
                )

        # =================================================
        # TAB 5: VISUALIZATIONS
        # =================================================

        with tabs[4]:

            page_intro(
                "VISUAL DATA EXPLORATION",
                "Visualizations",
                "Create charts to explore your dataset from different perspectives.",
            )

            numeric_columns = get_numeric_columns(dataframe)
            all_columns = dataframe.columns.tolist()

            chart_type = st.selectbox(
                "Choose visualization",
                [
                    "Histogram",
                    "Bar chart",
                    "Box plot",
                    "Scatter plot",
                    "Correlation heatmap",
                ],
            )

            try:
                figure = None

                if chart_type == "Histogram":

                    if not numeric_columns:
                        st.warning("No numerical columns available.")
                    else:
                        selected_column = st.selectbox(
                            "Select numerical column",
                            numeric_columns,
                        )

                        bins = st.slider(
                            "Number of bins",
                            5,
                            100,
                            30,
                        )

                        if st.button("Generate histogram"):
                            figure = (
                                st.session_state.pipeline
                                .create_visualization(
                                    "histogram",
                                    dataframe,
                                    column=selected_column,
                                    bins=bins,
                                )
                            )

                elif chart_type == "Bar chart":

                    selected_column = st.selectbox(
                        "Select column",
                        all_columns,
                    )

                    top_n = st.slider(
                        "Number of categories",
                        3,
                        30,
                        10,
                    )

                    if st.button("Generate bar chart"):
                        figure = (
                            st.session_state.pipeline
                            .create_visualization(
                                "bar",
                                dataframe,
                                column=selected_column,
                                top_n=top_n,
                            )
                        )

                elif chart_type == "Box plot":

                    if not numeric_columns:
                        st.warning("No numerical columns available.")
                    else:
                        selected_column = st.selectbox(
                            "Select numerical column",
                            numeric_columns,
                        )

                        if st.button("Generate box plot"):
                            figure = (
                                st.session_state.pipeline
                                .create_visualization(
                                    "box",
                                    dataframe,
                                    column=selected_column,
                                )
                            )

                elif chart_type == "Scatter plot":

                    if len(numeric_columns) < 2:
                        st.warning(
                            "At least two numerical columns are required."
                        )
                    else:
                        x_column = st.selectbox(
                            "X-axis",
                            numeric_columns,
                        )

                        y_options = [
                            column
                            for column in numeric_columns
                            if column != x_column
                        ]

                        y_column = st.selectbox(
                            "Y-axis",
                            y_options,
                        )

                        if st.button("Generate scatter plot"):
                            figure = (
                                st.session_state.pipeline
                                .create_visualization(
                                    "scatter",
                                    dataframe,
                                    x_column=x_column,
                                    y_column=y_column,
                                )
                            )

                elif chart_type == "Correlation heatmap":

                    if len(numeric_columns) < 2:
                        st.warning(
                            "At least two numerical columns are required."
                        )
                    else:
                        selected_columns = st.multiselect(
                            "Select columns",
                            numeric_columns,
                            default=numeric_columns[
                                :min(10, len(numeric_columns))
                            ],
                        )

                        if st.button("Generate correlation heatmap"):

                            if len(selected_columns) < 2:
                                st.warning(
                                    "Select at least two columns."
                                )
                            else:
                                figure = (
                                    st.session_state.pipeline
                                    .create_visualization(
                                        "correlation_heatmap",
                                        dataframe,
                                        columns=selected_columns,
                                    )
                                )

                if figure is not None:
                    display_chart(figure)

            except Exception as error:
                st.error(
                    f"Unable to generate visualization: {error}"
                )

        # =================================================
        # TAB 6: ASK YOUR DATA
        # =================================================

        with tabs[5]:

            page_intro(
                "CONVERSATIONAL ANALYTICS",
                "Ask Your Data",
                "Your dataset is connected. Ask a question and let your analyst do the calculations.",
            )

            render_query_chat(dataframe)

        # =================================================
        # TAB 7: AI INSIGHTS
        # =================================================

        with tabs[6]:

            page_intro(
                "INTELLIGENCE BRIEFING",
                "AI Insights",
                "An intelligent explanation of your dataset, grounded in computed analytical results.",
            )

            if insights is None:

                st.markdown(
                    """
                    <div class="hero-card">
                        <div class="status-pill">AI BRIEFING NOT GENERATED</div>
                        <div class="hero-title">
                            Your intelligence briefing is waiting.
                        </div>
                        <div class="hero-text">
                            Enable AI insights in the sidebar and run
                            the analysis again to generate an
                            intelligent briefing.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                insight_status = insights.get("status")

                provider = insights.get(
                    "provider",
                    "Unknown",
                )

                fallback_used = insights.get(
                    "fallback_used",
                    False,
                )

                if insight_status == "success":

                    st.markdown(
                        f"""
                        <div class="hero-card">
                            <div class="status-pill">
                                ● INTELLIGENCE GENERATED
                            </div>
                            <div class="hero-title">
                                Your data, explained.
                            </div>
                            <div class="hero-text">
                                Your AI analyst has reviewed the
                                computed analysis and generated
                                an evidence-grounded briefing.
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    provider_col, fallback_col = st.columns(2)

                    with provider_col:
                        st.markdown(
                            f"""
                            <div class="insight-card">
                                <div class="insight-label">
                                    AI PROVIDER
                                </div>
                                <div class="insight-body">
                                    ✦ {provider}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    with fallback_col:
                        st.markdown(
                            f"""
                            <div class="insight-card">
                                <div class="insight-label">
                                    PROVIDER STATUS
                                </div>
                                <div class="insight-body">
                                    {"Fallback provider used" if fallback_used else "Primary provider used"}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    generated_text = insights.get(
                        "generated_insights",
                        "",
                    )

                    st.markdown("#### ✦ Executive analysis")

                    if generated_text:
                        with st.container(border=True):
                            st.markdown(generated_text)
                    else:
                        st.info(
                            "The LLM did not return additional insights."
                        )

                else:

                    st.warning(
                        "AI insight generation is currently unavailable."
                    )

                    st.caption(
                        "Your deterministic analysis results remain available."
                    )

                observations = insights.get(
                    "observations",
                    [],
                )

                st.divider()

                st.markdown("#### Computed observations")

                if observations:

                    observation_columns = st.columns(2)

                    for index, observation in enumerate(observations):

                        with observation_columns[index % 2]:
                            st.markdown(
                                f"""
                                <div class="insight-card">
                                    <div class="insight-label">
                                        DATA OBSERVATION {index + 1}
                                    </div>
                                    <div class="insight-body">
                                        {str(observation)}
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                else:
                    st.info(
                        "No computed observations are available."
                    )

        # =================================================
        # TAB 8: REPORTS
        # =================================================

        with tabs[7]:

            page_intro(
                "EXPORT YOUR WORK",
                "Analysis reports",
                "Download a self-contained report of your dataset analysis.",
            )

            if report_html:

                st.markdown(
                    """
                    <div class="hero-card">
                        <div class="status-pill">● REPORT READY</div>
                        <div class="hero-title">
                            Your analysis is ready to export.
                        </div>
                        <div class="hero-text">
                            Download your HTML report and open it
                            in any modern web browser.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.download_button(
                    label="⬇️  Download HTML report",
                    data=report_html.encode("utf-8"),
                    file_name=(
                        f"{Path(uploaded_file.name).stem}_analysis_report.html"
                    ),
                    mime="text/html",
                    use_container_width=True,
                    type="primary",
                )

            else:

                st.info(
                    "Report generation was disabled. "
                    "Enable it in the sidebar and run analysis again."
                )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="developer-footer">
        <strong>AI Data Analyst Agent</strong><br>
        Built with Python · Pandas · Streamlit · Groq · Ollama<br>
        Developed by @Rajarshi-Yadav
        (IT Engineer, Computer Science Teacher)
    </div>
    """,
    unsafe_allow_html=True,
)