
import streamlit as st
import pandas as pd

from config.settings import Settings
from database.db_manager import DatabaseManager
from database.seed import seed_database
from src.llm.llm_client import LLMClient
from src.agent.sql_agent import SQLAgent


st.set_page_config(
    page_title="SQL Database Agent",
    page_icon="🗄️",
    layout="wide"
)


@st.cache_resource
def initialize_agent():
    settings = Settings()

    db = DatabaseManager(settings.DATABASE_URL)
    db.create_tables()
    seed_database(db)

    llm_client = LLMClient(provider=settings.LLM_PROVIDER)
    agent = SQLAgent(db, llm_client=llm_client)

    return agent


st.title("🗄️ AI SQL Database Agent")
st.caption(
    "Ask questions about your company database in natural language."
)

try:
    agent = initialize_agent()
except Exception as exc:
    st.error(f"Initialization failed: {exc}")
    st.stop()


question = st.text_area(
    "Enter your question",
    placeholder="Example: Show the top 5 highest-paid employees.",
    height=100
)

if st.button("Generate and Execute SQL", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Analyzing your question and executing SQL..."):
            result = agent.run(question)

        if result["success"]:
            st.success(result["summary"])

            st.subheader("Generated SQL")
            st.code(result["sql"], language="sql")

            st.subheader("Query Results")
            dataframe = result["dataframe"]

            st.dataframe(dataframe, use_container_width=True)

            if not dataframe.empty:
                csv = dataframe.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Download CSV",
                    data=csv,
                    file_name="query_results.csv",
                    mime="text/csv"
                )
        else:
            st.error(result["summary"])

            if result.get("sql"):
                st.subheader("Generated SQL")
                st.code(result["sql"], language="sql")

            if result.get("error"):
                st.caption(result["error"])


with st.sidebar:
    st.header("About")
    st.write("AI-powered natural-language-to-SQL application.")
    st.write("**Database:** SQLite")
    st.write("**Execution:** Read-only SQL")
    st.write("**LLM:** Hybrid Ollama / Gemini")