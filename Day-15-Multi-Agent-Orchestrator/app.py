import pandas as pd
import streamlit as st

from src.services.orchestration_service import OrchestrationService

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Multi-Agent Orchestrator • Rajarshi Yadav",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------
# Custom CSS & Animations
# Palette: Deep Cobalt (#080d1a), Electric Cyan (#06b6d4),
#          Hyper Violet (#8b5cf6), Emerald (#10b981)
# Note: All HTML blocks are strictly self-contained and
#       rendered via st.markdown(..., unsafe_allow_html=True)
#       so raw markup never leaks into visible text.
# ---------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;600&display=swap');

:root {
    --bg-cobalt: #080d1a;
    --surface-glass: rgba(15, 23, 42, 0.78);
    --cyan-beam: #06b6d4;
    --violet-pulse: #8b5cf6;
    --emerald-ok: #10b981;
    --amber-warn: #f59e0b;
    --rose-err: #f43f5e;
    --border-grid: rgba(139, 92, 246, 0.24);
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
}

.stApp {
    background-color: var(--bg-cobalt);
    background-image:
        radial-gradient(ellipse 65% 45% at 15% 10%, rgba(6, 182, 212, 0.14), transparent 60%),
        radial-gradient(ellipse 60% 45% at 88% 15%, rgba(139, 92, 246, 0.16), transparent 60%),
        radial-gradient(ellipse 70% 50% at 50% 100%, rgba(16, 185, 129, 0.08), transparent 65%);
    color: var(--text-primary);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

#MainMenu, footer, header { visibility: hidden; }

@keyframes floatUp {
    0% { opacity: 0; transform: translateY(16px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes dashFlow {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

@keyframes radarSweep {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

@keyframes nodeBreath {
    0%, 100% { box-shadow: 0 0 0 0 rgba(6, 182, 212, 0.45); }
    50% { box-shadow: 0 0 18px 2px rgba(139, 92, 246, 0.45); }
}

/* Command Header */
.cmd-header {
    padding: 2rem 2.3rem;
    border-radius: 22px;
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(24, 18, 48, 0.88));
    border: 1px solid var(--border-grid);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    animation: floatUp 0.55s ease-out forwards;
    margin-bottom: 1.4rem;
}

.series-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #67e8f9;
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(6, 182, 212, 0.35);
    margin-bottom: 0.75rem;
}

.cmd-title {
    font-size: 2.3rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 0;
    background: linear-gradient(90deg, #f8fafc 0%, #67e8f9 48%, #c4b5fd 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.cmd-sub {
    color: var(--text-secondary);
    font-size: 1rem;
    margin-top: 0.45rem;
    max-width: 780px;
}

/* Swarm Topology Bar */
.swarm-bar {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    align-items: center;
    gap: 6px;
    margin-top: 1.35rem;
    padding: 0.9rem 1rem;
    border-radius: 14px;
    background: rgba(8, 13, 26, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.14);
}

.swarm-node {
    text-align: center;
    padding: 0.55rem 0.4rem;
    border-radius: 10px;
    font-size: 0.78rem;
    font-weight: 700;
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid rgba(6, 182, 212, 0.3);
    animation: nodeBreath 3.2s ease-in-out infinite;
}

.swarm-connector {
    height: 3px;
    border-radius: 99px;
    background: linear-gradient(90deg, #06b6d4, #8b5cf6, #10b981, #06b6d4);
    background-size: 200% 100%;
    animation: dashFlow 2.2s linear infinite;
}

/* Panel Cards */
.panel-label {
    font-size: 1.08rem;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 0.65rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

.kpi-tile {
    background: var(--surface-glass);
    border: 1px solid var(--border-grid);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    transition: transform 0.22s ease, border-color 0.22s ease;
    animation: floatUp 0.45s ease-out forwards;
}

.kpi-tile:hover {
    transform: translateY(-3px);
    border-color: rgba(6, 182, 212, 0.6);
}

.kpi-title {
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-secondary);
}

.kpi-num {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.9rem;
    font-weight: 600;
    margin-top: 0.2rem;
}

/* Streaming Console */
.stream-card {
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    background: rgba(10, 15, 30, 0.92);
    border: 1px solid rgba(6, 182, 212, 0.4);
    margin: 0.75rem 0 1.25rem 0;
}

.stream-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0.75rem;
    font-weight: 700;
    color: #67e8f9;
}

.radar-ring {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    border: 2.5px solid transparent;
    border-top-color: #06b6d4;
    border-right-color: #8b5cf6;
    animation: radarSweep 0.95s linear infinite;
}

/* File Uploader (Dark Glass Dropzone & Contrast Fix) */
div[data-testid="stFileUploader"] {
    background: transparent !important;
}

div[data-testid="stFileUploader"] label,
div[data-testid="stFileUploader"] [data-testid="stWidgetLabel"] p {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}

div[data-testid="stFileUploader"] section,
div[data-testid="stFileUploaderDropzone"] {
    background: linear-gradient(145deg, rgba(13, 22, 43, 0.94), rgba(25, 19, 52, 0.90)) !important;
    border: 1.5px dashed rgba(6, 182, 212, 0.55) !important;
    border-radius: 16px !important;
    padding: 1.15rem 1.25rem !important;
    color: #e2e8f0 !important;
    transition: border-color 0.22s ease, box-shadow 0.22s ease, background 0.22s ease !important;
}

div[data-testid="stFileUploader"] section:hover,
div[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #c4b5fd !important;
    background: linear-gradient(145deg, rgba(17, 29, 56, 0.96), rgba(34, 24, 68, 0.92)) !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.22) !important;
}

div[data-testid="stFileUploader"] section > div,
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] small {
    background: transparent !important;
    color: #cbd5e1 !important;
}

div[data-testid="stFileUploader"] button {
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.22), rgba(139, 92, 246, 0.24)) !important;
    color: #67e8f9 !important;
    border: 1px solid rgba(6, 182, 212, 0.55) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stFileUploader"] button:hover {
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.36), rgba(139, 92, 246, 0.42)) !important;
    border-color: #c4b5fd !important;
    color: #ffffff !important;
}

/* Inputs, Alerts & Primary CTA */
div[data-testid="stTextArea"] textarea {
    background: rgba(12, 19, 36, 0.92) !important;
    border: 1px solid rgba(139, 92, 246, 0.35) !important;
    border-radius: 14px !important;
    color: #f8fafc !important;
}

div[data-testid="stAlert"] {
    background: rgba(13, 22, 43, 0.90) !important;
    border: 1px solid rgba(6, 182, 212, 0.38) !important;
    border-radius: 14px !important;
    color: #e2e8f0 !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] svg {
    color: #cbd5e1 !important;
    fill: #67e8f9 !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #06b6d4 0%, #8b5cf6 100%) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.75rem 1.5rem !important;
    box-shadow: 0 10px 28px rgba(6, 182, 212, 0.25) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}

div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 34px rgba(139, 92, 246, 0.38) !important;
}

/* Review Badge */
.review-banner {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 0.45rem 0.95rem;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.86rem;
    margin-bottom: 0.9rem;
}

.review-ok {
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(16, 185, 129, 0.45);
    color: #6ee7b7;
}

.review-warn {
    background: rgba(245, 158, 11, 0.16);
    border: 1px solid rgba(245, 158, 11, 0.45);
    color: #fcd34d;
}

/* Footer */
.agent-footer {
    margin-top: 2.5rem;
    padding: 1.15rem;
    border-top: 1px solid rgba(148, 163, 184, 0.16);
    text-align: center;
    color: var(--text-secondary);
    font-size: 0.86rem;
}

.agent-footer strong {
    color: #67e8f9;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def get_orchestration_service():
    return OrchestrationService()


# ---------------------------------------------------------
# Command Center Header & Swarm Topology
# ---------------------------------------------------------
st.markdown(
    """
    <div class="cmd-header">
        <div class="series-pill">Series Finale • Agent 15 of 15</div>
        <h1 class="cmd-title">🛰️ Multi-Agent Orchestrator</h1>
        <p class="cmd-sub">
            Collaborative LangGraph swarm for dataset profiling, business intelligence synthesis,
            and peer-reviewed executive reporting.
        </p>
        <div class="swarm-bar">
            <div class="swarm-node">📥 INGEST</div>
            <div class="swarm-connector"></div>
            <div class="swarm-node">📐 ANALYST</div>
            <div class="swarm-connector"></div>
            <div class="swarm-node">✍️ AUTHOR</div>
            <div class="swarm-connector"></div>
            <div class="swarm-node">🛡️ REVIEWER</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# Input Workspace
# ---------------------------------------------------------
left, right = st.columns([1.15, 0.85], gap="large")
dataframe = None

with left:
    st.markdown('<div class="panel-label">1. Dataset Ingestion</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

    if uploaded_file is not None:
        try:
            dataframe = pd.read_csv(uploaded_file)
            if dataframe.empty:
                st.error("The uploaded CSV is empty.")
                dataframe = None
            else:
                st.success("CSV loaded into memory.")
                c_a, c_b, c_c = st.columns(3)
                c_a.metric("Rows", f"{dataframe.shape[0]:,}")
                c_b.metric("Columns", dataframe.shape[1])
                c_c.metric("Missing Cells", int(dataframe.isna().sum().sum()))
                st.dataframe(dataframe.head(10), width="stretch")
        except Exception as exc:
            st.error(f"Could not read the CSV file: {exc}")

with right:
    st.markdown('<div class="panel-label">2. Business Objective</div>', unsafe_allow_html=True)
    goal = st.text_area(
        "What should the agents accomplish?",
        value=(
            "Analyze this dataset, identify important patterns, "
            "generate meaningful business insights, and prepare "
            "a professional business report."
        ),
        height=175,
        label_visibility="collapsed",
    )
    st.info(
        "Pandas computes deterministic statistics first; LangGraph agents "
        "plan, extract insights, draft the report, and run quality review."
    )

# Warm up orchestration service while user selects a dataset
service = get_orchestration_service()

st.divider()

run_clicked = st.button(
    "🚀 Launch Multi-Agent Orchestration",
    type="primary",
    width="stretch",
)

if run_clicked:
    if dataframe is None:
        st.warning("Please upload a valid CSV dataset first.")
    elif not goal.strip():
        st.warning("Please enter a business objective.")
    else:
        try:
            stream_container = st.container()
            with stream_container:
                st.markdown(
                    """
                    <div class="stream-card">
                        <div class="stream-header">
                            <div class="radar-ring"></div>
                            <span>Live Agent Swarm Stream</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                live_slot = st.empty()

            token_buffer = []

            def handle_token(token: str):
                token_buffer.append(str(token))
                # Render plain text/markdown inside the slot so raw HTML tags never leak
                live_slot.markdown("".join(token_buffer))

            with st.spinner("Orchestrating planner, analyst, writer, and reviewer..."):
                result = service.run(goal, dataframe, on_token=handle_token)

            live_slot.empty()
            st.success("Multi-agent orchestration completed.")

            summary = result["dataset_summary"]
            insights = result["insights"]
            missing_total = sum(summary["missing_values"].values())

            # Telemetry Row
            m1, m2, m3, m4 = st.columns(4)
            tiles = [
                ("Rows", f"{summary['rows']:,}", "#f8fafc"),
                ("Columns", summary["columns_count"], "#67e8f9"),
                ("Duplicate Rows", summary["duplicate_rows"], "#c4b5fd"),
                ("Missing Values", missing_total, "#fbbf24"),
            ]
            for col, (label, val, color) in zip([m1, m2, m3, m4], tiles):
                with col:
                    st.markdown(
                        f"""
                        <div class="kpi-tile">
                            <div class="kpi-title">{label}</div>
                            <div class="kpi-num" style="color:{color};">{val}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            st.markdown("")

            tab_report, tab_data, tab_plan, tab_raw = st.tabs(
                [
                    "📝 Executive Report",
                    "📊 Data Profile",
                    "🧠 Plan & Insights",
                    "🗂️ Raw Payload",
                ]
            )

            with tab_report:
                badge_cls = "review-ok" if result["review_approved"] else "review-warn"
                badge_txt = (
                    "✅ Reviewer Approved"
                    if result["review_approved"]
                    else "⚠️ Reviewer Requested Revisions"
                )
                st.markdown(
                    f'<div class="review-banner {badge_cls}">{badge_txt} '
                    f'• Attempts: {result["review_attempts"]}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(result["report"])
                st.download_button(
                    "⬇️ Download Business Report (.md)",
                    data=result["final_output"],
                    file_name="business_analysis_report.md",
                    mime="text/markdown",
                    width="stretch",
                )

            with tab_data:
                missing_df = pd.DataFrame(
                    [
                        {"Column": col, "Missing Values": cnt}
                        for col, cnt in summary["missing_values"].items()
                    ]
                )
                st.dataframe(missing_df, width="stretch", hide_index=True)

            with tab_plan:
                c_left, c_right = st.columns(2, gap="large")
                with c_left:
                    st.subheader("Execution Plan")
                    for idx, step in enumerate(result["plan"]["steps"], start=1):
                        st.markdown(f"**{idx}.** {step}")
                with c_right:
                    st.subheader("Key Findings")
                    for finding in insights["key_findings"]:
                        st.markdown(f"- {finding}")
                    st.subheader("Recommendations")
                    for rec in insights["recommendations"]:
                        st.markdown(f"- {rec}")

            with tab_raw:
                st.json(result)

        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            st.info(
                "Check that Ollama is running and the configured model is available."
            )

# ---------------------------------------------------------
# Developer Credit Footer
# ---------------------------------------------------------
st.markdown(
    """
    <div class="agent-footer">
        Engineered by <strong>Rajarshi Yadav</strong> • Agentic AI Series Finale (15/15) •
        Python · LangGraph · Pandas · Streamlit · Ollama
    </div>
    """,
    unsafe_allow_html=True,
)