import json
import streamlit as st

from src.llm.llm_client import LLMClient
from src.agent.email_agent import EmailAgent


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Email Assistant",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# INSANE DARK INBOX COMMAND-CENTER STYLING
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --indigo: #6366F1;
        --violet: #A855F7;
        --cyan: #38BDF8;
        --surface: #111522;
        --surface-elevated: #171D30;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F8FAFC;
    }

    /* Fix bright white Streamlit header bar */
    header[data-testid="stHeader"] {
        background: rgba(9, 11, 18, 0.88) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #6366F1, #A855F7, #38BDF8) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(99, 102, 241, 0.15), transparent 36%),
            radial-gradient(circle at 88% 12%, rgba(168, 85, 247, 0.10), transparent 32%),
            #090B12;
    }

    .block-container {
        max-width: 1460px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E121D 0%, #090C14 100%) !important;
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

    /* Hero Header */
    .mail-hero {
        background: linear-gradient(135deg, rgba(17, 21, 34, 0.96) 0%, rgba(23, 29, 48, 0.96) 100%);
        border: 1px solid rgba(99, 102, 241, 0.32);
        border-left: 4px solid #6366F1;
        border-radius: 18px;
        padding: 1.5rem 1.85rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45), 0 0 26px rgba(99, 102, 241, 0.1);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .mail-title {
        font-size: 1.9rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #A5B4FC 50%, #D8B4FE 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .mail-subtitle {
        color: #94A3B8;
        font-size: 0.95rem;
        margin: 0.35rem 0 0 0;
    }

    .pipeline-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(99, 102, 241, 0.15);
        border: 1px solid rgba(129, 140, 248, 0.45);
        color: #C7D2FE;
        padding: 0.42rem 0.95rem;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        background: #818CF8;
        border-radius: 50%;
        box-shadow: 0 0 10px #818CF8;
    }

    /* 4-Step Pipeline Strip */
    .pipeline-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .step-card {
        background: linear-gradient(145deg, #141929, #0F131F);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.85rem 1rem;
    }

    .step-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        font-weight: 700;
        color: #818CF8;
        letter-spacing: 0.08em;
    }

    .step-name {
        font-size: 0.9rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 2px;
    }

    .step-desc {
        font-size: 0.77rem;
        color: #94A3B8;
        margin-top: 2px;
    }

    /* Metrics */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #171D30, #111522);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1rem 1.2rem;
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 0.76rem !important;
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

    /* Inputs */
    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0E121D !important;
        border-color: rgba(148, 163, 184, 0.24) !important;
        color: #F8FAFC !important;
        border-radius: 11px !important;
    }

    .stTextArea textarea:focus,
    .stTextInput input:focus {
        border-color: #818CF8 !important;
        box-shadow: 0 0 0 1px #818CF8 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #111522;
        padding: 6px;
        border-radius: 13px;
        border: 1px solid var(--border);
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        color: #94A3B8;
        font-weight: 600;
        padding: 9px 16px;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.26), rgba(168, 85, 247, 0.24)) !important;
        color: #E0E7FF !important;
        border: 1px solid rgba(129, 140, 248, 0.45) !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #9333EA 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(165, 180, 252, 0.4) !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 24px rgba(79, 70, 229, 0.35);
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 28px rgba(147, 51, 234, 0.45);
    }

    .stButton > button[kind="secondary"] {
        background-color: #141929 !important;
        color: #CBD5E1 !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 10px !important;
    }

    .stButton > button[kind="secondary"]:hover {
        border-color: #818CF8 !important;
        color: #E0E7FF !important;
    }

    /* Cards & Panels */
    .panel-card {
        background: linear-gradient(145deg, #151B2C, #101421);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
    }

    .panel-label {
        color: #A5B4FC;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.5rem;
    }

    .reply-box {
        background: linear-gradient(145deg, #121829, #0D111D);
        border: 1px solid rgba(56, 189, 248, 0.32);
        border-left: 4px solid #38BDF8;
        border-radius: 14px;
        padding: 1.3rem 1.45rem;
        color: #E2E8F0;
        white-space: pre-wrap;
        font-size: 0.94rem;
        line-height: 1.7;
    }

    .pill {
        display: inline-block;
        background: #171D30;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 6px;
        padding: 3px 9px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .dev-card {
        background: linear-gradient(145deg, #171D30, #111522);
        border: 1px solid rgba(129, 140, 248, 0.3);
        border-radius: 12px;
        padding: 14px;
        margin-top: 8px;
    }

    .mail-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.83rem;
        line-height: 1.85;
        padding-top: 12px;
    }

    .mail-footer strong {
        color: #CBD5E1;
    }

    hr {
        border-color: var(--border) !important;
    }

    @media (max-width: 900px) {
        .pipeline-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE & SAMPLES
# =========================================================

SAMPLE_EMAILS = {
    "Client Escalation": (
        "Hi Team,\n\n"
        "Our production webhook stopped firing after yesterday's deployment, "
        "and billing alerts are piling up. Can someone confirm the ETA for a "
        "fix before our 4:00 PM IST review?\n\n"
        "Thanks,\nAnanya"
    ),
    "Partnership Pitch": (
        "Hello Rajarshi,\n\n"
        "We loved your 15 AI Agents series and would like to invite you to "
        "host a 45-minute technical workshop next month. Are you open to "
        "discussing dates this Thursday?\n\n"
        "Best,\nVikram"
    ),
}

if "email_body" not in st.session_state:
    st.session_state.email_body = ""

if "reply_instructions" not in st.session_state:
    st.session_state.reply_instructions = ""

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "last_provider" not in st.session_state:
    st.session_state.last_provider = "gemini"


# =========================================================
# HEADER & 4-STAGE PIPELINE STRIP
# =========================================================

st.markdown(
    """
    <div class="mail-hero">
        <div>
            <h1 class="mail-title">📧 AI Email Assistant</h1>
            <p class="mail-subtitle">
                Multi-stage inbox intelligence: summarize threads, classify urgency, extract entities, and draft replies.
            </p>
        </div>
        <div class="pipeline-pill">
            <span class="pulse-dot"></span> 4-STEP LLM CHAIN • READY
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="pipeline-grid">
        <div class="step-card">
            <div class="step-num">STAGE 01</div>
            <div class="step-name">Summarizer</div>
            <div class="step-desc">Core gist, key points &amp; actions</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 02</div>
            <div class="step-name">Classifier</div>
            <div class="step-desc">Category, urgency &amp; sentiment</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 03</div>
            <div class="step-name">Extractor</div>
            <div class="step-desc">Structured JSON entities</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 04</div>
            <div class="step-name">Reply Drafter</div>
            <div class="step-desc">Tone-matched response</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("## ⚙️ Agent Settings")
    st.caption("Configure model routing & presets")

    provider = st.selectbox(
        "LLM Provider",
        ["gemini", "ollama"],
    )

    st.info("The agent executes **4 sequential LLM calls** per analysis.")

    st.divider()

    st.markdown("### ⚡ Load Sample Email")
    for label, sample_text in SAMPLE_EMAILS.items():
        if st.button(f"Load: {label}", key=f"sample_{label}", use_container_width=True):
            st.session_state.email_body = sample_text
            st.rerun()

    if st.button("🧹 Clear Composer", use_container_width=True):
        st.session_state.email_body = ""
        st.session_state.reply_instructions = ""
        st.session_state.analysis_result = None
        st.rerun()

    st.divider()

    st.markdown("### 🔌 Runtime Stack")
    st.markdown(
        f"""
        <div>
            <span class="pill">Provider: {provider.upper()}</span>
            <span class="pill">Pydantic</span>
            <span class="pill">Streamlit</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        """
        <div class="dev-card">
            <div style="color:#A5B4FC;font-size:0.68rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">
                Developed By
            </div>
            <div style="color:#F8FAFC;font-size:0.95rem;font-weight:700;margin-top:3px;">
                Rajarshi Yadav
            </div>
            <div style="color:#94A3B8;font-size:0.77rem;margin-top:2px;">
                IT Engineer • AI/ML Builder
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# COMPOSER & ACTION BAR
# =========================================================

left_in, right_in = st.columns([2.2, 1], gap="large")

with left_in:
    email_text = st.text_area(
        "Email content",
        value=st.session_state.email_body,
        height=230,
        placeholder="Paste the original email here...",
    )

with right_in:
    instructions = st.text_area(
        "Reply instructions (optional)",
        value=st.session_state.reply_instructions,
        height=230,
        placeholder="Example: Keep the reply short, clear, and professional.",
    )

analyze_clicked = st.button(
    "⚡ Analyze Email & Draft Reply",
    type="primary",
    use_container_width=True,
)

if analyze_clicked:
    st.session_state.email_body = email_text
    st.session_state.reply_instructions = instructions

    if not email_text.strip():
        st.warning("Please enter an email first.")
    else:
        try:
            with st.spinner("Running 4-stage LLM analysis pipeline..."):
                client = LLMClient(provider=provider)
                agent = EmailAgent(client)
                result = agent.analyze(email_text, instructions=instructions)

            st.session_state.analysis_result = result
            st.session_state.last_provider = provider
            st.toast("Email analysis completed!")
        except Exception as error:
            st.error(f"Email analysis failed: {error}")


# =========================================================
# RESULTS WORKSPACE
# =========================================================

result = st.session_state.analysis_result

if result is not None:
    st.divider()
    st.success(f"Analysis complete via **{st.session_state.last_provider.upper()}**.")

    summary_tab, classification_tab, extraction_tab, reply_tab = st.tabs(
        [
            "📝 Summary",
            "🏷️ Classification",
            "🧩 Extraction",
            "✉️ Draft Reply",
        ]
    )

    with summary_tab:
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-label">Executive Summary</div>
                <div style="color:#F1F5F9;font-size:0.98rem;line-height:1.65;">
                    {result.summary.summary}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        s_col1, s_col2 = st.columns(2, gap="large")
        with s_col1:
            st.markdown("#### Key Points")
            if result.summary.key_points:
                for point in result.summary.key_points:
                    st.markdown(f"- {point}")
            else:
                st.caption("No key points detected.")

        with s_col2:
            st.markdown("#### Action Items")
            if result.summary.action_items:
                for item in result.summary.action_items:
                    st.markdown(f"- [ ] {item}")
            else:
                st.caption("No action items detected.")

    with classification_tab:
        col1, col2, col3 = st.columns(3)
        col1.metric("Category", result.classification.category.value.title())
        col2.metric("Urgency", result.classification.urgency.value.title())
        col3.metric("Sentiment", result.classification.sentiment.value.title())

        st.markdown(
            f"""
            <div class="panel-card" style="margin-top:0.85rem;">
                <div class="panel-label">Classification Rationale</div>
                <div style="color:#E2E8F0;line-height:1.65;">{result.classification.reason}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with extraction_tab:
        extracted_dict = result.extraction.model_dump()
        st.markdown("#### Structured Entities")
        st.json(extracted_dict)
        st.download_button(
            "⬇️ Download Extraction JSON",
            data=json.dumps(extracted_dict, indent=2).encode("utf-8"),
            file_name="email_extraction.json",
            mime="application/json",
        )

    with reply_tab:
        reply = result.reply
        draft = f"{reply.greeting}\n\n{reply.body}\n\n{reply.closing}"

        r_col1, r_col2 = st.columns([3, 1])
        with r_col1:
            st.text_input("Subject", value=reply.subject, key="reply_subject_view")
        with r_col2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            st.markdown(f'<span class="pill">Tone: {reply.tone}</span>', unsafe_allow_html=True)

        st.markdown("#### Preview")
        st.markdown(f'<div class="reply-box">{draft}</div>', unsafe_allow_html=True)

        st.download_button(
            "⬇️ Download Reply Draft (.txt)",
            data=f"Subject: {reply.subject}\n\n{draft}".encode("utf-8"),
            file_name="reply_draft.txt",
            mime="text/plain",
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="mail-footer">
        <strong>AI Email Assistant</strong> • Python · Streamlit · Gemini / Ollama<br>
        Developed by <strong>Rajarshi Yadav</strong> (IT Engineer • 15 Days / 15 AI Agents)
    </div>
    """,
    unsafe_allow_html=True,
)