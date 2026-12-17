import streamlit as st
import pandas as pd

from config.settings import Settings
from database.db_manager import DatabaseManager
from database.seed import seed_database
from src.llm.llm_client import LLMClient
from src.agent.sql_agent import SQLAgent


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI SQL Database Agent",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# PREMIUM DARK SQL COMMAND-CENTER STYLING
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --emerald: #10B981;
        --cyan: #06B6D4;
        --surface: #111722;
        --surface-elevated: #161E2E;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F1F5F9;
    }

    /* Fix bright white Streamlit header bar */
    header[data-testid="stHeader"] {
        background: rgba(9, 13, 20, 0.88) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #10B981, #06B6D4, #3B82F6) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 10% 0%, rgba(16, 185, 129, 0.12), transparent 34%),
            radial-gradient(circle at 90% 10%, rgba(6, 182, 212, 0.08), transparent 30%),
            #090D14;
    }

    .block-container {
        max-width: 1420px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E141F 0%, #0A0E16 100%) !important;
        border-right: 1px solid var(--border);
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #F1F5F9 !important;
    }

    section[data-testid="stSidebar"] .stCaption {
        color: #94A3B8 !important;
    }

    /* Hero Banner */
    .sql-hero {
        background: linear-gradient(135deg, rgba(17, 23, 34, 0.96) 0%, rgba(15, 23, 42, 0.96) 100%);
        border: 1px solid rgba(16, 185, 129, 0.28);
        border-left: 4px solid #10B981;
        border-radius: 16px;
        padding: 1.5rem 1.85rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45), 0 0 24px rgba(16, 185, 129, 0.08);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .sql-title {
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #34D399 55%, #38BDF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .sql-subtitle {
        color: #94A3B8;
        font-size: 0.94rem;
        margin: 0.35rem 0 0 0;
    }

    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(16, 185, 129, 0.4);
        color: #34D399;
        padding: 0.4rem 0.9rem;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        font-weight: 600;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        background: #10B981;
        border-radius: 50%;
        box-shadow: 0 0 10px #10B981;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #161E2E, #111722);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 0.78rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600 !important;
    }

    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }

    /* Text Area */
    .stTextArea textarea {
        background-color: #111722 !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 12px !important;
        color: #F8FAFC !important;
        font-size: 0.96rem !important;
    }

    .stTextArea textarea:focus {
        border-color: #10B981 !important;
        box-shadow: 0 0 0 1px #10B981 !important;
    }

    /* Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #059669 0%, #0284C7 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(52, 211, 153, 0.35) !important;
        border-radius: 10px !important;
        font-weight: 650 !important;
        box-shadow: 0 6px 20px rgba(5, 150, 105, 0.3);
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.45);
    }

    .stButton > button[kind="secondary"] {
        background-color: #141B29 !important;
        color: #CBD5E1 !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 10px !important;
        font-size: 0.85rem !important;
        transition: all 0.2s ease;
    }

    .stButton > button[kind="secondary"]:hover {
        border-color: #10B981 !important;
        color: #34D399 !important;
        background-color: rgba(16, 185, 129, 0.08) !important;
    }

    /* Download Button */
    .stDownloadButton > button {
        background: #141B29 !important;
        color: #34D399 !important;
        border: 1px solid rgba(16, 185, 129, 0.4) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Tech Pills & Info Cards */
    .tech-pill {
        display: inline-block;
        background: #161E2E;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 6px;
        padding: 3px 9px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .developer-card {
        background: linear-gradient(145deg, #161E2E, #111722);
        border: 1px solid rgba(16, 185, 129, 0.25);
        border-radius: 12px;
        padding: 14px;
        margin-top: 10px;
    }

    .developer-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.83rem;
        line-height: 1.85;
        padding-top: 12px;
    }

    .developer-footer strong {
        color: #CBD5E1;
    }

    div[data-testid="stExpander"] {
        background-color: #111722;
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

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "sql_question_input" not in st.session_state:
    st.session_state.sql_question_input = ""


# =========================================================
# AGENT INITIALIZATION
# =========================================================

@st.cache_resource
def initialize_agent():
    settings = Settings()

    db = DatabaseManager(settings.DATABASE_URL)
    db.create_tables()
    seed_database(db)

    llm_client = LLMClient(provider=settings.LLM_PROVIDER)
    agent = SQLAgent(db, llm_client=llm_client)

    return agent


try:
    agent = initialize_agent()
except Exception as exc:
    st.error(f"Initialization failed: {exc}")
    st.stop()


# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
    <div class="sql-hero">
        <div>
            <h1 class="sql-title">🗄️ AI SQL Database Agent</h1>
            <p class="sql-subtitle">
                Translate natural language questions into safe, read-only SQL queries and instant tabular insights.
            </p>
        </div>
        <div class="status-badge">
            <span class="pulse-dot"></span> READ-ONLY SQL • ONLINE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## 🗄️ SQL Workspace")
    st.caption("Natural-language-to-SQL intelligence agent")

    st.divider()

    st.markdown("### ⚙️ Architecture")
    st.markdown(
        """
        <div>
            <span class="tech-pill">SQLite</span>
            <span class="tech-pill">Read-Only SQL</span>
            <span class="tech-pill">Ollama</span>
            <span class="tech-pill">Gemini</span>
            <span class="tech-pill">Pandas</span>
            <span class="tech-pill">Streamlit</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown("### 🛡️ Safety Guardrails")
    st.caption("• Executes strictly read-only `SELECT` queries.")
    st.caption("• Blocks destructive DDL/DML operations.")
    st.caption("• Validates generated SQL before execution.")

    st.divider()

    if st.session_state.query_history:
        st.markdown(f"### 🕘 Recent Queries ({len(st.session_state.query_history)})")
        for item in st.session_state.query_history[-5:][::-1]:
            icon = "✅" if item["success"] else "⚠️"
            st.caption(f"{icon} {item['question'][:45]}...")
        if st.button("Clear History", use_container_width=True):
            st.session_state.query_history = []
            st.rerun()
        st.divider()

    st.markdown(
        """
        <div class="developer-card">
            <div style="color:#34D399;font-size:0.7rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">
                Developed By
            </div>
            <div style="color:#F8FAFC;font-size:0.95rem;font-weight:700;margin-top:4px;">
                Rajarshi Yadav
            </div>
            <div style="color:#94A3B8;font-size:0.78rem;margin-top:2px;">
                IT Engineer • AI/ML Builder
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# QUICK EXAMPLE QUERIES
# =========================================================

st.markdown("#### ⚡ Quick Queries")

examples = [
    "Show the top 5 highest-paid employees.",
    "Count employees in each department.",
    "What is the average salary by department?",
    "Show all recent records.",
]

ex_cols = st.columns(4)
for idx, ex in enumerate(examples):
    with ex_cols[idx]:
        if st.button(ex, key=f"ex_{idx}", use_container_width=True):
            st.session_state.sql_question_input = ex
            st.rerun()


# =========================================================
# QUERY INPUT PANEL
# =========================================================

st.markdown("#### 💬 Ask Your Database")

question = st.text_area(
    "Enter your question",
    value=st.session_state.sql_question_input,
    placeholder="Example: Show the top 5 highest-paid employees.",
    height=105,
    label_visibility="collapsed",
)

btn_col1, btn_col2 = st.columns([4, 1])

with btn_col1:
    run_clicked = st.button(
        "⚡ Generate and Execute SQL",
        type="primary",
        use_container_width=True,
    )

with btn_col2:
    if st.button("🧹 Clear", use_container_width=True):
        st.session_state.sql_question_input = ""
        st.rerun()


# =========================================================
# EXECUTION & RESULTS
# =========================================================

if run_clicked:
    st.session_state.sql_question_input = question

    if not question.strip():
        st.warning("Please enter a question to query the database.")
    else:
        with st.spinner("Translating to SQL and executing safely..."):
            result = agent.run(question)

        st.session_state.query_history.append(
            {
                "question": question,
                "success": result.get("success", False),
            }
        )

        st.divider()

        if result["success"]:
            dataframe = result["dataframe"]

            st.success(result["summary"])

            # Telemetry Metrics Row
            m1, m2, m3 = st.columns(3)
            m1.metric("Rows Returned", f"{len(dataframe):,}")
            m2.metric("Columns", f"{len(dataframe.columns):,}")
            m3.metric("Execution Mode", "READ-ONLY")

            tab_results, tab_sql = st.tabs(["📊 Query Results", "🧾 Generated SQL"])

            with tab_results:
                st.dataframe(
                    dataframe,
                    use_container_width=True,
                    hide_index=True,
                )

                if not dataframe.empty:
                    csv = dataframe.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "⬇️ Download Results as CSV",
                        data=csv,
                        file_name="query_results.csv",
                        mime="text/csv",
                    )

            with tab_sql:
                st.code(result["sql"], language="sql")

        else:
            st.error(result["summary"])

            if result.get("sql"):
                with st.expander("🧾 View Generated SQL", expanded=True):
                    st.code(result["sql"], language="sql")

            if result.get("error"):
                with st.expander("🔍 Technical Error Details"):
                    st.caption(result["error"])


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="developer-footer">
        <strong>AI SQL Database Agent</strong> • Python · Streamlit · SQLite · Hybrid Ollama / Gemini<br>
        Developed by <strong>Rajarshi Yadav</strong> (IT Engineer • 15 Days / 15 AI Agents)
    </div>
    """,
    unsafe_allow_html=True,
)