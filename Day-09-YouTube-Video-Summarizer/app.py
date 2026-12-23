import re
import streamlit as st

from src.services.video_intelligence import VideoIntelligenceService


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DARK STUDIO STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --crimson: #F43F5E;
        --violet: #A855F7;
        --surface: #111520;
        --surface-elevated: #171D2E;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F8FAFC;
    }

    /* Fix bright white Streamlit header bar */
    header[data-testid="stHeader"] {
        background: rgba(9, 11, 17, 0.88) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #F43F5E, #FB7185, #A855F7) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(244, 63, 94, 0.14), transparent 35%),
            radial-gradient(circle at 88% 12%, rgba(168, 85, 247, 0.10), transparent 32%),
            #090B11;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E121C 0%, #090C13 100%) !important;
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
    .yt-hero {
        background: linear-gradient(135deg, rgba(17, 21, 32, 0.96) 0%, rgba(23, 29, 46, 0.96) 100%);
        border: 1px solid rgba(244, 63, 94, 0.32);
        border-left: 4px solid #F43F5E;
        border-radius: 18px;
        padding: 1.5rem 1.85rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45), 0 0 26px rgba(244, 63, 94, 0.1);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .yt-title {
        font-size: 1.9rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #FDA4AF 55%, #D8B4FE 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .yt-subtitle {
        color: #94A3B8;
        font-size: 0.95rem;
        margin: 0.35rem 0 0 0;
    }

    .studio-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: rgba(244, 63, 94, 0.15);
        border: 1px solid rgba(251, 113, 133, 0.45);
        color: #FECDD3;
        padding: 0.42rem 0.95rem;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        background: #F43F5E;
        border-radius: 50%;
        box-shadow: 0 0 10px #F43F5E;
    }

    /* Pipeline Strip */
    .pipeline-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .step-card {
        background: linear-gradient(145deg, #141926, #0E121D);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 0.85rem 1rem;
    }

    .step-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        font-weight: 700;
        color: #FB7185;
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
        background: linear-gradient(145deg, #171D2E, #111520);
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
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0E121C !important;
        border-color: rgba(148, 163, 184, 0.24) !important;
        color: #F8FAFC !important;
        border-radius: 11px !important;
    }

    .stTextInput input:focus {
        border-color: #FB7185 !important;
        box-shadow: 0 0 0 1px #FB7185 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #111520;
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
        background: linear-gradient(135deg, rgba(244, 63, 94, 0.24), rgba(168, 85, 247, 0.22)) !important;
        color: #FFE4E6 !important;
        border: 1px solid rgba(251, 113, 133, 0.45) !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #E11D48 0%, #9333EA 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(253, 164, 175, 0.4) !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        box-shadow: 0 8px 24px rgba(225, 29, 72, 0.35);
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 28px rgba(244, 63, 94, 0.45);
    }

    .stDownloadButton > button {
        background: #141926 !important;
        color: #FDA4AF !important;
        border: 1px solid rgba(244, 63, 94, 0.38) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Cards & Boxes */
    .summary-box {
        background: linear-gradient(145deg, #151A29, #0F131E);
        border: 1px solid rgba(244, 63, 94, 0.28);
        border-left: 4px solid #F43F5E;
        border-radius: 16px;
        padding: 22px 24px;
        line-height: 1.75;
        color: #E2E8F0;
        font-size: 0.96rem;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    }

    .transcript-box {
        background: #0D111A;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 18px 20px;
        color: #CBD5E1;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.83rem;
        line-height: 1.7;
        max-height: 460px;
        overflow-y: auto;
        white-space: pre-wrap;
    }

    .pill {
        display: inline-block;
        background: #171D2E;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 6px;
        padding: 3px 9px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .dev-card {
        background: linear-gradient(145deg, #171D2E, #111520);
        border: 1px solid rgba(244, 63, 94, 0.3);
        border-radius: 12px;
        padding: 14px;
        margin-top: 8px;
    }

    .yt-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.83rem;
        line-height: 1.85;
        padding-top: 12px;
    }

    .yt-footer strong {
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


# --------------------------------------------------
# HELPERS & SESSION STATE
# --------------------------------------------------

def extract_youtube_id(url: str) -> str | None:
    patterns = [
        r"(?:v=|/v/|embed/|youtu\.be/)([A-Za-z0-9_-]{11})",
        r"(?:shorts/)([A-Za-z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url.strip())
        if match:
            return match.group(1)
    return None


if "video_result" not in st.session_state:
    st.session_state.video_result = None

if "video_url_state" not in st.session_state:
    st.session_state.video_url_state = ""

if "history" not in st.session_state:
    st.session_state.history = []


# --------------------------------------------------
# HEADER & PIPELINE STRIP
# --------------------------------------------------

st.markdown(
    """
    <div class="yt-hero">
        <div>
            <h1 class="yt-title">🎥 YouTube Video Intelligence Agent</h1>
            <p class="yt-subtitle">
                Extract transcripts, clean noisy captions, and synthesize structured AI summaries.
            </p>
        </div>
        <div class="studio-pill">
            <span class="pulse-dot"></span> VIDEO PIPELINE • READY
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
            <div class="step-name">Extraction</div>
            <div class="step-desc">Pulls raw YouTube captions</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 02</div>
            <div class="step-name">Cleaning</div>
            <div class="step-desc">Removes noise &amp; filler gaps</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 03</div>
            <div class="step-name">Synthesis</div>
            <div class="step-desc">LLM-powered key takeaways</div>
        </div>
        <div class="step-card">
            <div class="step-num">STAGE 04</div>
            <div class="step-name">Export</div>
            <div class="step-desc">Summary &amp; transcript files</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("## ⚙️ Studio Configuration")
    st.caption("Model routing & session history")

    provider = st.selectbox(
        "Select LLM Provider",
        ["ollama", "gemini"],
        index=0,
    )

    st.divider()

    st.markdown("### 🔌 Runtime Stack")
    st.markdown(
        f"""
        <div>
            <span class="pill">LLM: {provider.upper()}</span>
            <span class="pill">Transcript API</span>
            <span class="pill">Streamlit</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.history:
        st.divider()
        st.markdown("### 🕘 Recent Videos")
        for idx, item in enumerate(reversed(st.session_state.history[-5:])):
            label = item["video_id"] or item["url"][:28]
            if st.button(f"▶ {label}", key=f"hist_{idx}", use_container_width=True):
                st.session_state.video_url_state = item["url"]
                st.session_state.video_result = item["result"]
                st.rerun()

    st.divider()

    st.markdown(
        """
        <div class="dev-card">
            <div style="color:#FDA4AF;font-size:0.68rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">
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
# VIDEO INPUT & PREVIEW
# --------------------------------------------------

st.markdown("### 🔗 Analyze a YouTube Video")

in_col, btn_col = st.columns([3.5, 1], gap="medium")

with in_col:
    youtube_url = st.text_input(
        "YouTube Video URL",
        value=st.session_state.video_url_state,
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="collapsed",
    )

with btn_col:
    analyze_button = st.button(
        "🚀 Analyze Video",
        type="primary",
        use_container_width=True,
    )

video_id = extract_youtube_id(youtube_url)

if analyze_button:
    st.session_state.video_url_state = youtube_url

    if not youtube_url.strip():
        st.warning("Please enter a YouTube video URL.")
    else:
        try:
            service = VideoIntelligenceService(provider=provider)
            with st.spinner("Extracting transcript and generating AI summary..."):
                result = service.analyze_video(youtube_url)

            st.session_state.video_result = result
            st.session_state.history.append(
                {
                    "url": youtube_url.strip(),
                    "video_id": video_id,
                    "result": result,
                }
            )
            st.toast("Video analysis completed!")
        except Exception as e:
            st.error(f"Video analysis failed: {e}")


# --------------------------------------------------
# RESULTS WORKSPACE
# --------------------------------------------------

result = st.session_state.video_result

if result is not None:
    summary_text = result.get("summary", "")
    transcript_text = result.get("transcript", "")

    summary_words = len(summary_text.split())
    transcript_words = len(transcript_text.split())
    read_minutes = max(1, round(summary_words / 200))

    st.divider()
    st.success("Video analysis completed successfully.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Provider", provider.upper())
    m2.metric("Summary Words", f"{summary_words:,}")
    m3.metric("Transcript Words", f"{transcript_words:,}")
    m4.metric("Est. Read Time", f"{read_minutes} min")

    content_col, preview_col = st.columns([1.85, 1], gap="large")

    with content_col:
        tab_summary, tab_transcript, tab_export = st.tabs(
            ["📝 AI Summary", "📄 Cleaned Transcript", "⬇️ Export"]
        )

        with tab_summary:
            st.markdown(
                f'<div class="summary-box">{summary_text}</div>',
                unsafe_allow_html=True,
            )

        with tab_transcript:
            st.markdown(
                f'<div class="transcript-box">{transcript_text}</div>',
                unsafe_allow_html=True,
            )

        with tab_export:
            st.markdown("Download your processed intelligence artifacts:")
            ex1, ex2 = st.columns(2)
            with ex1:
                st.download_button(
                    label="⬇️ Download Summary (.txt)",
                    data=summary_text,
                    file_name="youtube_video_summary.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with ex2:
                st.download_button(
                    label="⬇️ Download Transcript (.txt)",
                    data=transcript_text,
                    file_name="youtube_transcript.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

    with preview_col:
        st.markdown("#### 🎬 Video Preview")
        if video_id:
            st.video(f"https://www.youtube.com/watch?v={video_id}")
            st.caption(f"Video ID: `{video_id}`")
        else:
            st.info("Paste a standard YouTube watch, share, or shorts URL to embed a preview.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="yt-footer">
        <strong>YouTube Video Intelligence Agent</strong> • Python · Streamlit · Ollama / Gemini<br>
        Developed by <strong>Rajarshi Yadav</strong> (IT Engineer • 15 Days / 15 AI Agents)
    </div>
    """,
    unsafe_allow_html=True,
)