
import streamlit as st

from src.services.video_intelligence import VideoIntelligenceService


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon="🎥",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0.3rem;
    }

    .subtitle {
        text-align: center;
        color: #888888;
        margin-bottom: 2rem;
    }

    .summary-box {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.3);
        line-height: 1.7;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🎥 YouTube Video Summarizer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Transform lengthy YouTube videos into '
    'clear, structured insights using AI.</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.header("⚙️ Configuration")

    provider = st.selectbox(
        "Select LLM Provider",
        ["ollama", "gemini"],
        index=0
    )

    st.divider()

    st.markdown("### About")
    st.write(
        "This AI agent extracts YouTube transcripts, "
        "cleans the content, and generates structured summaries."
    )

    st.markdown("### Pipeline")
    st.write(
        "1. Transcript Extraction\n"
        "2. Transcript Cleaning\n"
        "3. AI Summarization\n"
        "4. Results"
    )


# --------------------------------------------------
# VIDEO INPUT
# --------------------------------------------------

st.subheader("Analyze a YouTube Video")

youtube_url = st.text_input(
    "YouTube Video URL",
    placeholder="https://www.youtube.com/watch?v=..."
)

analyze_button = st.button(
    "🚀 Analyze Video",
    type="primary",
    use_container_width=True
)


# --------------------------------------------------
# VIDEO ANALYSIS
# --------------------------------------------------

if analyze_button:

    if not youtube_url.strip():
        st.warning("Please enter a YouTube video URL.")

    else:

        try:
            service = VideoIntelligenceService(provider=provider)

            with st.spinner(
                "Analyzing video... Please wait."
            ):
                result = service.analyze_video(youtube_url)

            st.success("Video analysis completed successfully!")

            # ------------------------------------------
            # SUMMARY
            # ------------------------------------------

            st.markdown("## 📝 AI Generated Summary")

            st.markdown(
                f'<div class="summary-box">{result["summary"]}</div>',
                unsafe_allow_html=True
            )

            # ------------------------------------------
            # TRANSCRIPT
            # ------------------------------------------

            st.markdown("## 📄 Cleaned Transcript")

            with st.expander("View Full Transcript"):
                st.write(result["transcript"])

            # ------------------------------------------
            # DOWNLOAD SUMMARY
            # ------------------------------------------

            st.download_button(
                label="⬇️ Download Summary",
                data=result["summary"],
                file_name="youtube_video_summary.txt",
                mime="text/plain"
            )

            # ------------------------------------------
            # DOWNLOAD TRANSCRIPT
            # ------------------------------------------

            st.download_button(
                label="⬇️ Download Transcript",
                data=result["transcript"],
                file_name="youtube_transcript.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"Video analysis failed: {e}")
