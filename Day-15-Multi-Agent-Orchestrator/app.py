
import streamlit as st
import pandas as pd

from src.services.orchestration_service import OrchestrationService

st.set_page_config(
    page_title="Multi-Agent Orchestrator",
    page_icon="🤖",
    layout="wide",
)

@st.cache_resource
def get_orchestration_service():
    return OrchestrationService()

st.title("🤖 Multi-Agent Orchestrator")
st.caption(
    "A collaborative AI system for dataset analysis "
    "and professional business reporting."
)

st.markdown(
    """
    Upload a CSV dataset, describe your business objective,
    and let a team of specialist AI agents work together
    to generate a reviewed business report.
    """
)

st.divider()

left, right = st.columns([1, 1])

with left:
    st.subheader("1. Dataset")

    uploaded_file = st.file_uploader(
        "Upload your CSV file",
        type=["csv"],
    )

    dataframe = None

    if uploaded_file is not None:
        try:
            dataframe = pd.read_csv(uploaded_file)

            if dataframe.empty:
                st.error("The uploaded CSV is empty.")
                dataframe = None
            else:
                st.success("CSV uploaded successfully.")
                st.write(
                    f"**Rows:** {dataframe.shape[0]}  |  "
                    f"**Columns:** {dataframe.shape[1]}"
                )

                st.dataframe(
                    dataframe.head(10),
                    use_container_width="stretch",
                )

        except Exception as exc:
            st.error(f"Could not read the CSV file: {exc}")

with right:
    st.subheader("2. Business Objective")

    goal = st.text_area(
        "What should the agents accomplish?",
        value=(
            "Analyze this dataset, identify important patterns, "
            "generate meaningful business insights, and prepare "
            "a professional business report."
        ),
        height=160,
    )

    st.info(
        "The Data Analyst calculates dataset statistics with "
        "Pandas. The AI agents interpret those statistics and "
        "prepare the report."
    )

st.divider()

if st.button(
    "🚀 Run Multi-Agent Analysis",
    type="primary",
    use_container_width=True,
):
    if dataframe is None:
        st.warning("Please upload a valid CSV dataset first.")

    elif not goal.strip():
        st.warning("Please enter a business objective.")

    else:
        try:
            with st.spinner(
                "Specialist agents are collaborating. "
                "This may take a few minutes..."
            ):
                service = get_orchestration_service()
                result = service.run(goal, dataframe)

            st.success("Multi-agent analysis completed!")

            st.divider()
            st.header("📊 Dataset Analysis")

            summary = result["dataset_summary"]

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric("Rows", summary["rows"])
            metric2.metric("Columns", summary["columns_count"])
            metric3.metric(
                "Duplicate Rows",
                summary["duplicate_rows"],
            )

            st.subheader("Missing Values")

            missing = pd.DataFrame(
                [
                    {
                        "Column": column,
                        "Missing Values": count,
                    }
                    for column, count
                    in summary["missing_values"].items()
                ]
            )

            st.dataframe(
                missing,
                use_container_width=True,
                hide_index=True,
            )

            st.subheader("Execution Plan")

            for index, step in enumerate(
                result["plan"]["steps"],
                start=1,
            ):
                st.write(f"{index}. {step}")

            st.subheader("💡 Business Insights")

            insights = result["insights"]

            for finding in insights["key_findings"]:
                st.markdown(f"- {finding}")

            st.subheader("Recommendations")

            for recommendation in insights["recommendations"]:
                st.markdown(f"- {recommendation}")

            st.divider()
            st.header("📝 Final Business Report")

            if result["review_approved"]:
                st.success("Reviewer status: Approved")
            else:
                st.warning("Reviewer status: Not approved")

            st.markdown(result["report"])

            st.caption(
                f"Review attempts: {result['review_attempts']}"
            )

            st.download_button(
                "⬇️ Download Business Report",
                data=result["final_output"],
                file_name="business_analysis_report.md",
                mime="text/markdown",
                use_container_width=True,
            )

        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            st.info(
                "Check that Ollama is running and the configured "
                "model is available."
            )

st.divider()

st.caption(
    "Built with Python · LangGraph · Pandas · Streamlit · Ollama"
)