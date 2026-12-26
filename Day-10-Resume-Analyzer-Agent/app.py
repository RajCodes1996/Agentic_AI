import json
import streamlit as st

from src.services.resume_parser import ResumeParser
from src.utils.text_cleaner import TextCleaner
from src.services.information_extractor import InformationExtractor
from src.services.resume_analyzer import ResumeAnalyzer
from src.services.scoring_service import ResumeScoringService


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DARK TALENT-INTELLIGENCE STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    :root {
        --cyan: #22D3EE;
        --indigo: #6366F1;
        --emerald: #10B981;
        --amber: #F59E0B;
        --surface: #101622;
        --surface-elevated: #161F30;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F8FAFC;
    }

    /* Fix bright white Streamlit header bar */
    header[data-testid="stHeader"] {
        background: rgba(8, 11, 18, 0.88) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #22D3EE, #6366F1, #10B981) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(34, 211, 238, 0.12), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(99, 102, 241, 0.12), transparent 32%),
            #080B12;
    }

    .block-container {
        max-width: 1460px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D121D 0%, #080B12 100%) !important;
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

    /* Dark PDF Dropzone */
    section[data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(145deg, #131B2C 0%, #0D131F 100%) !important;
        border: 1.5px dashed rgba(34, 211, 238, 0.45) !important;
        border-radius: 14px !important;
        transition: all 0.2s ease;
    }

    section[data-testid="stFileUploaderDropzone"]:hover {
        border-color: #22D3EE !important;
        box-shadow: 0 0 22px rgba(34, 211, 238, 0.14);
    }

    section[data-testid="stFileUploaderDropzone"] span,
    section[data-testid="stFileUploaderDropzone"] small,
    section[data-testid="stFileUploaderDropzone"] div {
        color: #CBD5E1 !important;
    }

    section[data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(135deg, #0891B2, #4F46E5) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }

    /* Hero Banner */
    .cv-hero {
        background: linear-gradient(135deg, rgba(16, 22, 34, 0.96) 0%, rgba(22, 31, 48, 0.96) 100%);
        border: 1px solid rgba(34, 211, 238, 0.3);
        border-left: 4px solid #22D3EE;
        border-radius: 18px;
        padding: 1.5rem 1.85rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45), 0 0 24px rgba(34, 211, 238, 0.08);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .cv-title {
        font-size: 1.9rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #67E8F9 55%, #A5B4FC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .cv-subtitle {
        color: #94A3B8;
        font-size: 0.95rem;
        margin: 0.35rem 0 0 0;
    }

    .ats-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(34, 211, 238, 0.14);
        border: 1px solid rgba(34, 211, 238, 0.42);
        color: #67E8F9;
        padding: 0.42rem 0.95rem;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        background: #22D3EE;
        border-radius: 50%;
        box-shadow: 0 0 10px #22D3EE;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #161F30, #101622);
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
        font-size: 1.65rem !important;
        font-weight: 700 !important;
    }

    /* Inputs */
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0D121D !important;
        border-color: rgba(148, 163, 184, 0.24) !important;
        color: #F8FAFC !important;
        border-radius: 11px !important;
    }

    .stTextArea textarea:focus {
        border-color: #22D3EE !important;
        box-shadow: 0 0 0 1px #22D3EE !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #101622;
        padding: 6px;
        border-radius: 13px;
        border: 1px solid var(--border);
        flex-wrap: wrap;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        color: #94A3B8;
        font-weight: 600;
        padding: 9px 15px;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(34, 211, 238, 0.2), rgba(99, 102, 241, 0.24)) !important;
        color: #ECFEFF !important;
        border: 1px solid rgba(34, 211, 238, 0.42) !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Primary Button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0891B2 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(103, 232, 249, 0.45) !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 24px rgba(8, 145, 178, 0.35);
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 28px rgba(34, 211, 238, 0.45);
    }

    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #22D3EE 0%, #6366F1 100%) !important;
    }

    /* Cards & Chips */
    .panel-card {
        background: linear-gradient(145deg, #141C2B, #0E141F);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 1.2rem 1.35rem;
        margin-bottom: 1rem;
    }

    .panel-label {
        color: #67E8F9;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.5rem;
    }

    .chip {
        display: inline-block;
        background: #172133;
        color: #E2E8F0;
        border: 1px solid rgba(148, 163, 184, 0.24);
        border-radius: 999px;
        padding: 4px 11px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        margin: 3px;
    }

    .chip-match {
        background: rgba(16, 185, 129, 0.16);
        color: #6EE7B7;
        border: 1px solid rgba(16, 185, 129, 0.45);
    }

    .pill {
        display: inline-block;
        background: #161F30;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 6px;
        padding: 3px 9px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .dev-card {
        background: linear-gradient(145deg, #161F30, #101622);
        border: 1px solid rgba(34, 211, 238, 0.3);
        border-radius: 12px;
        padding: 14px;
        margin-top: 8px;
    }

    .cv-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.83rem;
        line-height: 1.85;
        padding-top: 12px;
    }

    .cv-footer strong {
        color: #CBD5E1;
    }

    hr {
        border-color: var(--border) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "resume_result" not in st.session_state:
    st.session_state.resume_result = None


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="cv-hero">
        <div>
            <h1 class="cv-title">📄 AI Resume Intelligence Studio</h1>
            <p class="cv-subtitle">
                Parse PDF resumes, compute ATS-style score breakdowns, benchmark against job descriptions, and generate AI career briefs.
            </p>
        </div>
        <div class="ats-pill">
            <span class="pulse-dot"></span> SCORING + LLM • READY
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.caption("Inference & scoring engine")

    provider = st.selectbox(
        "Select LLM Provider",
        options=["groq", "ollama"],
        index=0,
        format_func=lambda value: value.capitalize(),
    )

    st.info(
        "**Groq** runs cloud-based inference. **Ollama** runs locally on your machine."
    )

    st.divider()

    st.markdown("### 🔌 Pipeline Stack")
    st.markdown(
        f"""
        <div>
            <span class="pill">Provider: {provider.upper()}</span>
            <span class="pill">PyMuPDF</span>
            <span class="pill">Heuristic ATS</span>
            <span class="pill">Streamlit</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        """
        <div class="dev-card">
            <div style="color:#67E8F9;font-size:0.68rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">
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


# --------------------------------------------------
# INPUT SECTION
# --------------------------------------------------

in_left, in_right = st.columns([1.05, 1.35], gap="large")

with in_left:
    st.markdown("### 📤 Upload Resume (PDF)")
    uploaded_file = st.file_uploader(
        "Choose a PDF resume",
        type=["pdf"],
        help="Upload a text-based PDF resume.",
        label_visibility="collapsed",
    )
    if uploaded_file is not None:
        st.success(f"Ready: **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")

with in_right:
    st.markdown("### 🎯 Target Job Description (Optional)")
    job_description = st.text_area(
        "Paste the job description (optional)",
        placeholder="Paste target role requirements, tech stack, or responsibilities...",
        height=145,
        label_visibility="collapsed",
    )

analyze_button = st.button(
    "🚀 Run Resume Intelligence",
    type="primary",
    use_container_width=True,
    disabled=uploaded_file is None,
)


# --------------------------------------------------
# ANALYSIS PIPELINE
# --------------------------------------------------

if analyze_button:
    try:
        with st.spinner("Extracting resume text..."):
            parser = ResumeParser()
            raw_text = parser.extract_text(uploaded_file)
            cleaned_text = TextCleaner.clean(raw_text)
            if not cleaned_text:
                raise ValueError("Resume contains no readable text.")

        with st.spinner("Extracting candidate information..."):
            extractor = InformationExtractor()
            extracted_info = extractor.extract(cleaned_text)

        with st.spinner("Calculating resume score..."):
            scoring_service = ResumeScoringService()
            score_result = scoring_service.calculate_score(
                extracted_info,
                job_description,
            )

        with st.spinner(f"Analyzing resume using {provider.capitalize()}..."):
            analyzer = ResumeAnalyzer(provider=provider)
            ai_analysis = analyzer.analyze(
                cleaned_text,
                job_description,
            )

        st.session_state.resume_result = {
            "provider": provider,
            "filename": uploaded_file.name,
            "extracted_info": extracted_info,
            "score_result": score_result,
            "ai_analysis": ai_analysis,
            "job_description": job_description,
        }
        st.toast("Resume analysis completed!")

    except (ValueError, RuntimeError) as error:
        st.error(f"Analysis failed: {error}")
    except Exception as error:
        st.error(f"An unexpected error occurred: {error}")


# --------------------------------------------------
# RESULTS WORKSPACE
# --------------------------------------------------

payload = st.session_state.resume_result

if payload is not None:
    extracted_info = payload["extracted_info"]
    score_result = payload["score_result"]
    ai_analysis = payload["ai_analysis"]
    used_provider = payload["provider"]
    score = score_result["total_score"]
    matching_set = set(score_result.get("matching_skills", []))

    if score >= 80:
        verdict = "STRONG MATCH"
    elif score >= 60:
        verdict = "COMPETITIVE"
    else:
        verdict = "NEEDS TUNING"

    st.divider()
    st.success(f"Analysis complete for **{payload['filename']}** via **{used_provider.upper()}**.")

    # Top Telemetry Row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Score", f"{score}/100")
    m2.metric("Skills Identified", len(extracted_info["skills"]))
    m3.metric("Certifications", len(extracted_info["certifications"]))
    m4.metric("Readiness Tier", verdict)

    st.progress(min(max(score / 100, 0.0), 1.0), text=f"Heuristic ATS Readiness: {score}/100")

    tab_score, tab_profile, tab_eval, tab_ai, tab_export = st.tabs(
        [
            "📊 Score Breakdown",
            "👤 Profile & Skills",
            "🎯 Evaluation",
            "🤖 AI Briefing",
            "⬇️ Export",
        ]
    )

    with tab_score:
        st.markdown("#### Criterion Breakdown")
        breakdown = score_result.get("breakdown", {})
        if breakdown:
            b_cols = st.columns(2, gap="large")
            for idx, (criterion, details) in enumerate(breakdown.items()):
                maximum = max(details["maximum"], 1)
                ratio = min(max(details["score"] / maximum, 0.0), 1.0)
                with b_cols[idx % 2]:
                    with st.container(border=True):
                        st.markdown(f"**{criterion.replace('_', ' ').title()}**")
                        st.progress(ratio)
                        st.caption(f"{details['score']} / {details['maximum']} points")
        else:
            st.info("No score breakdown criteria available.")

    with tab_profile:
        p_left, p_right = st.columns(2, gap="large")
        with p_left:
            st.markdown(
                f"""
                <div class="panel-card">
                    <div class="panel-label">Candidate Contact</div>
                    <div><strong>Name:</strong> {extracted_info["name"] or "Not found"}</div>
                    <div><strong>Email:</strong> {extracted_info["email"] or "Not found"}</div>
                    <div><strong>Phone:</strong> {extracted_info["phone"] or "Not found"}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("#### 🎓 Education")
            if extracted_info["education"]:
                for item in extracted_info["education"]:
                    st.markdown(f"- {item}")
            else:
                st.caption("No education information detected.")

        with p_right:
            st.markdown("#### 🏅 Certifications")
            if extracted_info["certifications"]:
                for item in extracted_info["certifications"]:
                    st.markdown(f"- {item}")
            else:
                st.caption("No certifications detected.")

            st.markdown("#### 💡 Technical Skills")
            if extracted_info["skills"]:
                chips_html = "".join(
                    f'<span class="chip {"chip-match" if skill in matching_set else ""}">{skill}</span>'
                    for skill in extracted_info["skills"]
                )
                st.markdown(f"<div>{chips_html}</div>", unsafe_allow_html=True)
                if matching_set:
                    st.caption("Green chips indicate direct matches against your target job description.")
            else:
                st.warning("No predefined technical skills detected.")

    with tab_eval:
        e_left, e_right = st.columns(2, gap="large")
        with e_left:
            st.markdown("#### ✅ Strengths")
            if score_result["strengths"]:
                for item in score_result["strengths"]:
                    st.success(item)
            else:
                st.caption("No strengths identified yet.")

        with e_right:
            st.markdown("#### ⚠️ Improvement Areas")
            if score_result["improvement_areas"]:
                for item in score_result["improvement_areas"]:
                    st.warning(item)
            else:
                st.info("No major improvement areas identified.")

    with tab_ai:
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-label">Executive Career Critique ({used_provider.upper()})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(ai_analysis)

    with tab_export:
        report_md = (
            f"# Resume Analysis Report — {payload['filename']}\n\n"
            f"- **Provider:** {used_provider.upper()}\n"
            f"- **Overall Score:** {score}/100 ({verdict})\n"
            f"- **Skills Identified:** {len(extracted_info['skills'])}\n"
            f"- **Certifications:** {len(extracted_info['certifications'])}\n\n"
            f"## AI Briefing\n\n{ai_analysis}\n"
        )
        ex1, ex2 = st.columns(2)
        with ex1:
            st.download_button(
                "⬇️ Download Report (.md)",
                data=report_md.encode("utf-8"),
                file_name="resume_analysis_report.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with ex2:
            st.download_button(
                "⬇️ Download Extracted JSON",
                data=json.dumps(
                    {
                        "score_result": score_result,
                        "extracted_info": extracted_info,
                    },
                    indent=2,
                    default=str,
                ).encode("utf-8"),
                file_name="resume_analysis.json",
                mime="application/json",
                use_container_width=True,
            )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="cv-footer">
        <strong>AI Resume Intelligence Studio</strong> • Python · Streamlit · PyMuPDF · Groq / Ollama<br>
        Developed by <strong>Rajarshi Yadav</strong> (IT Engineer • 15 Days / 15 AI Agents)<br>
        <em>Note: Resume scores are heuristic estimates, not objective measures of candidate quality.</em>
    </div>
    """,
    unsafe_allow_html=True,
)