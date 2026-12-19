import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from database.db_manager import DatabaseManager
from src.agent.support_agent import SupportAgent
from src.llm.llm_client import LLMClient


# --------------------------------------------------
# Configuration
# --------------------------------------------------

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///data/support.db"
)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# Premium Dark Triage Theme
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --amber: #F59E0B;
        --amber-soft: rgba(245, 158, 11, 0.14);
        --surface: #111722;
        --surface-elevated: #172030;
        --border: rgba(148, 163, 184, 0.16);
        --muted: #94A3B8;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F8FAFC;
    }

    /* Fix white top header bar */
    header[data-testid="stHeader"] {
        background: rgba(10, 13, 20, 0.88) !important;
        backdrop-filter: blur(12px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }

    header[data-testid="stHeader"] * {
        color: #CBD5E1 !important;
    }

    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #F59E0B, #F97316, #38BDF8) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(245, 158, 11, 0.12), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(56, 189, 248, 0.08), transparent 30%),
            #0A0D14;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F1520 0%, #0A0E16 100%) !important;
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
    .support-hero {
        background: linear-gradient(135deg, rgba(17, 23, 34, 0.96) 0%, rgba(23, 32, 48, 0.95) 100%);
        border: 1px solid rgba(245, 158, 11, 0.28);
        border-left: 4px solid #F59E0B;
        border-radius: 16px;
        padding: 1.45rem 1.8rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45), 0 0 24px rgba(245, 158, 11, 0.08);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .support-title {
        font-size: 1.85rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #FBBF24 60%, #38BDF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .support-subtitle {
        color: #94A3B8;
        font-size: 0.94rem;
        margin: 0.35rem 0 0 0;
    }

    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: var(--amber-soft);
        border: 1px solid rgba(245, 158, 11, 0.42);
        color: #FCD34D;
        padding: 0.4rem 0.9rem;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        font-weight: 600;
    }

    .live-dot {
        width: 8px;
        height: 8px;
        background: #F59E0B;
        border-radius: 50%;
        box-shadow: 0 0 10px #F59E0B;
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #172030, #111722);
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
        font-size: 1.6rem !important;
        font-weight: 700 !important;
    }

    /* Form & Inputs */
    div[data-testid="stForm"] {
        background: linear-gradient(145deg, rgba(17, 23, 34, 0.95), rgba(14, 19, 29, 0.95));
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.35rem;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0E141F !important;
        border-color: rgba(148, 163, 184, 0.22) !important;
        color: #F8FAFC !important;
        border-radius: 10px !important;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #D97706 0%, #EA580C 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(251, 191, 36, 0.4) !important;
        border-radius: 10px !important;
        font-weight: 650 !important;
        box-shadow: 0 6px 18px rgba(217, 119, 6, 0.28);
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 24px rgba(245, 158, 11, 0.42);
    }

    /* Triage & AI Response Cards */
    .triage-card {
        background: linear-gradient(145deg, #172030, #111722);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.15rem 1.3rem;
        margin-bottom: 0.85rem;
    }

    .triage-label {
        color: #FBBF24;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.35rem;
    }

    .draft-box {
        background: linear-gradient(145deg, #121A29, #0E141F);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-left: 4px solid #38BDF8;
        border-radius: 14px;
        padding: 1.25rem 1.45rem;
        color: #E2E8F0;
        line-height: 1.65;
    }

    .meta-pill {
        display: inline-block;
        background: #172030;
        color: #CBD5E1;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 6px;
        padding: 3px 9px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        margin: 2px;
    }

    .dev-card {
        background: linear-gradient(145deg, #172030, #111722);
        border: 1px solid rgba(245, 158, 11, 0.28);
        border-radius: 12px;
        padding: 13px;
        margin-top: 8px;
    }

    .support-footer {
        text-align: center;
        color: #64748B;
        font-size: 0.82rem;
        line-height: 1.85;
        padding-top: 12px;
    }

    .support-footer strong {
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
# Initialize backend resources
# --------------------------------------------------

@st.cache_resource
def initialize_database():
    db = DatabaseManager(DATABASE_URL)
    db.create_tables()
    return db


@st.cache_resource
def initialize_agent():
    db = initialize_database()
    llm_client = LLMClient(provider=LLM_PROVIDER)
    return SupportAgent(db, llm_client)


db = initialize_database()
agent = initialize_agent()


# --------------------------------------------------
# Header
# --------------------------------------------------

st.markdown(
    f"""
    <div class="support-hero">
        <div>
            <h1 class="support-title">🎧 AI Customer Support &amp; Ticket Triage</h1>
            <p class="support-subtitle">
                Autonomous classification, sentiment detection, priority routing, and draft responses.
            </p>
        </div>
        <div class="live-pill">
            <span class="live-dot"></span> {LLM_PROVIDER.upper()} • TRIAGE ACTIVE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.markdown("## 🎧 Support Center")
    st.caption("AI-powered ticket management")

    st.divider()

    page = st.radio(
        "Navigation",
        ["Submit Ticket", "Ticket Dashboard"],
    )

    st.divider()

    st.markdown("### ⚙️ Runtime Stack")
    st.markdown(
        f"""
        <div>
            <span class="meta-pill">LLM: {LLM_PROVIDER.upper()}</span>
            <span class="meta-pill">SQLite</span>
            <span class="meta-pill">Auto-Routing</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        """
        <div class="dev-card">
            <div style="color:#FBBF24;font-size:0.68rem;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;">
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
# Submit Ticket
# --------------------------------------------------

if page == "Submit Ticket":

    st.markdown("### ✉️ Submit a Customer Support Ticket")
    st.caption("Tickets are automatically categorized, scored for urgency, routed to a department, and drafted.")

    with st.form("ticket_submission_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        with c1:
            customer_name = st.text_input("Customer Name", placeholder="e.g. Priya Sharma")
        with c2:
            customer_email = st.text_input("Customer Email", placeholder="e.g. priya@example.com")

        subject = st.text_input("Ticket Subject", placeholder="e.g. Payment Refund Delay")
        description = st.text_area(
            "Describe your issue",
            placeholder="Share order ID, error details, or impact...",
            height=150,
        )

        submitted = st.form_submit_button(
            "⚡ Process Ticket",
            use_container_width=True,
        )

    if submitted:
        if not all([
            customer_name.strip(),
            customer_email.strip(),
            subject.strip(),
            description.strip(),
        ]):
            st.error("Please complete all fields.")
        else:
            with st.spinner("AI is analyzing and processing your ticket..."):
                result = agent.process_ticket(
                    customer_name=customer_name,
                    customer_email=customer_email,
                    subject=subject,
                    description=description,
                )

            if result["success"]:
                st.success(f"Ticket #{result['ticket_id']} created and triaged successfully.")

                m1, m2, m3 = st.columns(3)
                m1.metric("Category", result["category"].title())
                m2.metric("Sentiment", result["sentiment"].title())
                m3.metric("Priority", result["priority"].upper())

                r1, r2 = st.columns(2)
                with r1:
                    st.markdown(
                        f"""
                        <div class="triage-card">
                            <div class="triage-label">Assigned Department</div>
                            <div style="font-size:1.05rem;font-weight:700;color:#F8FAFC;">{result['department']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with r2:
                    st.markdown(
                        f"""
                        <div class="triage-card">
                            <div class="triage-label">Ticket Status</div>
                            <div style="font-size:1.05rem;font-weight:700;color:#34D399;">{result['status'].replace('_', ' ').title()}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                st.markdown("#### 💬 AI-Generated Customer Response")
                st.markdown(
                    f'<div class="draft-box">{result["response"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.error(result["error"])


# --------------------------------------------------
# Ticket Dashboard
# --------------------------------------------------

elif page == "Ticket Dashboard":

    st.markdown("### 📊 Customer Support Dashboard")
    st.caption("Monitor queue health, filter tickets by triage attributes, and update resolution statuses.")

    tickets = agent.ticket_service.get_all_tickets()

    if not tickets:
        st.info("No support tickets have been submitted yet.")
    else:
        ticket_data = [
            {
                "Ticket ID": ticket.id,
                "Customer ID": ticket.customer_id,
                "Subject": ticket.subject,
                "Category": ticket.category,
                "Sentiment": ticket.sentiment,
                "Priority": ticket.priority,
                "Department": ticket.assigned_department,
                "Status": ticket.status,
                "Created At": ticket.created_at,
            }
            for ticket in tickets
        ]

        df = pd.DataFrame(ticket_data)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Tickets", len(df))
        col2.metric("Open Tickets", int((df["Status"] == "open").sum()))
        col3.metric("Critical Tickets", int((df["Priority"] == "critical").sum()))
        col4.metric("Resolved Tickets", int((df["Status"] == "resolved").sum()))

        st.divider()

        # Filters
        f1, f2, f3 = st.columns(3)
        with f1:
            status_filter = st.multiselect(
                "Status",
                sorted(df["Status"].dropna().unique().tolist()),
                default=sorted(df["Status"].dropna().unique().tolist()),
            )
        with f2:
            priority_filter = st.multiselect(
                "Priority",
                sorted(df["Priority"].dropna().unique().tolist()),
                default=sorted(df["Priority"].dropna().unique().tolist()),
            )
        with f3:
            category_filter = st.multiselect(
                "Category",
                sorted(df["Category"].dropna().unique().tolist()),
                default=sorted(df["Category"].dropna().unique().tolist()),
            )

        filtered_df = df[
            df["Status"].isin(status_filter)
            & df["Priority"].isin(priority_filter)
            & df["Category"].isin(category_filter)
        ]

        st.markdown("#### 🧾 Support Tickets")
        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True,
        )

        # Distributions side-by-side
        ch1, ch2 = st.columns(2, gap="large")
        with ch1:
            st.markdown("#### Priority Distribution")
            st.bar_chart(df["Priority"].value_counts(), color="#F59E0B")
        with ch2:
            st.markdown("#### Status Distribution")
            st.bar_chart(df["Status"].value_counts(), color="#38BDF8")

        st.divider()
        st.markdown("#### 🛠️ Manage Ticket Status")

        u1, u2, u3 = st.columns([2, 2, 1])
        with u1:
            selected_ticket_id = st.selectbox(
                "Select Ticket ID",
                df["Ticket ID"].tolist(),
            )
        with u2:
            selected_status = st.selectbox(
                "Update Status",
                ["open", "in_progress", "resolved", "closed"],
            )
        with u3:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("Update Status", use_container_width=True):
                updated = agent.ticket_service.update_status(
                    selected_ticket_id,
                    selected_status,
                )
                if updated:
                    st.success("Ticket status updated successfully!")
                    st.rerun()
                else:
                    st.error("Unable to update ticket status.")


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="support-footer">
        <strong>AI Customer Support &amp; Ticket Triage</strong> • Python · Streamlit · SQLite<br>
        Developed by <strong>Rajarshi Yadav</strong> (IT Engineer • 15 Days / 15 AI Agents)
    </div>
    """,
    unsafe_allow_html=True,
)