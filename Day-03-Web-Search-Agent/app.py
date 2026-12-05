
import streamlit as st

from config.settings import settings
from src.pipeline.research_agent import (
    ResearchAgent,
    ResearchAgentError,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Web Search Agent",
    page_icon="🔎",
    layout="wide",
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 700;
        margin-bottom: 0;
    }
    .subtitle {
        color: #888888;
        margin-top: 5px;
        margin-bottom: 25px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<p class="main-title">🔎 Web Search Agent</p>',
    unsafe_allow_html=True,
)

st.markdown(
    '<p class="subtitle">'
    'AI-powered web research, content extraction, '
    'and evidence-based report generation.'
    '</p>',
    unsafe_allow_html=True,
)

st.divider()

# --------------------------------------------------
# SIDEBAR CONFIGURATION
# --------------------------------------------------

with st.sidebar:
    st.header("⚙️ Research Settings")

    provider = st.selectbox(
        "LLM Provider",
        options=["hybrid", "ollama", "gemini"],
        index=0,
        format_func=lambda value: value.capitalize(),
    )

    max_results = st.slider(
        "Maximum Search Results",
        min_value=1,
        max_value=20,
        value=settings.MAX_SEARCH_RESULTS,
    )

    st.divider()

    st.subheader("About")
    st.caption(
        "This agent searches the web, extracts webpage "
        "content, and generates research reports using "
        "your selected LLM provider."
    )

    st.caption(
        f"Search provider: {settings.SEARCH_PROVIDER}"
    )

# --------------------------------------------------
# RESEARCH INPUT
# --------------------------------------------------

st.subheader("What would you like to research?")

query = st.text_area(
    "Research Topic",
    placeholder=(
        "Example: Latest developments in "
        "Artificial Intelligence"
    ),
    height=100,
    label_visibility="collapsed",
)

start_research = st.button(
    "🚀 Start Research",
    type="primary",
    use_container_width=True,
)

# --------------------------------------------------
# RESEARCH EXECUTION
# --------------------------------------------------

if start_research:

    if not query.strip():
        st.warning("Please enter a research topic.")

    else:
        settings.LLM_PROVIDER = provider

        agent = ResearchAgent()

        try:
            with st.spinner(
                "Researching the web and generating your report..."
            ):
                result = agent.research(
                    query=query.strip(),
                    max_results=max_results,
                )

            st.success("Research completed successfully!")

            # ------------------------------------------
            # RESEARCH REPORT
            # ------------------------------------------

            st.header("📄 Research Report")

            st.markdown(result.report)

            st.download_button(
                label="⬇️ Download Research Report",
                data=result.report,
                file_name="research_report.md",
                mime="text/markdown",
                use_container_width=True,
            )

            # ------------------------------------------
            # CITATION VALIDATION
            # ------------------------------------------

            st.divider()
            st.header("🔍 Citation Validation")

            validation = result.citation_validation

            if validation is not None:
                if validation.is_valid:
                    st.success(
                        "Citation format and source numbering "
                        "passed validation."
                    )
                else:
                    st.warning(
                        "Citation validation detected issues."
                    )

                st.write(validation)

                st.caption(
                    "This checks citation format and source "
                    "numbering, not whether each claim is "
                    "actually supported by its cited webpage."
                )
            else:
                st.info("Citation validation is unavailable.")

            # ------------------------------------------
            # SOURCE REFERENCES
            # ------------------------------------------

            st.divider()
            st.header("🌐 Research Sources")

            for index, source in enumerate(
                result.research_results,
                start=1,
            ):
                with st.expander(
                    f"Source {index}: {source.title}"
                ):
                    st.write(f"**URL:** {source.url}")

                    st.write(
                        f"**Extraction Status:** "
                        f"{source.extraction_status}"
                    )

                    st.write(
                        f"**Search Score:** {source.score}"
                    )

                    if source.extraction_error:
                        st.warning(source.extraction_error)

                    st.write(source.content)

                    st.link_button(
                        "Open Original Webpage",
                        source.url,
                    )

        except ResearchAgentError as error:
            st.error(f"Research failed: {error}")

        except Exception as error:
            st.error(
                "An unexpected application error occurred."
            )
            st.exception(error)