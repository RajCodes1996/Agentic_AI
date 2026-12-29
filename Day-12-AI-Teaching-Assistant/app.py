import html
import time
import streamlit as st
import streamlit.components.v1 as components

from src.graph.workflow import build_teaching_graph


st.set_page_config(
    page_title="AI Teaching Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# Warm Editorial Studio CSS (Amber / Gold / Terracotta)
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #FDF8F5;
    }

    header[data-testid="stHeader"] {
        background: rgba(12, 9, 8, 0.86) !important;
        backdrop-filter: blur(14px);
        border-bottom: 1px solid rgba(251, 191, 36, 0.14);
    }
    header[data-testid="stHeader"] * { color: #E7D8CE !important; }
    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #F59E0B, #EA580C, #14B8A6) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(ellipse 65% 40% at 50% -8%, rgba(245, 158, 11, 0.16), transparent 70%),
            radial-gradient(ellipse 45% 35% at 90% 15%, rgba(234, 88, 12, 0.12), transparent 65%),
            #0C0908;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.75rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #15100E 0%, #0C0908 100%) !important;
        border-right: 1px solid rgba(251, 191, 36, 0.14);
    }

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        padding: 1.15rem 1.55rem;
        border-radius: 16px;
        background: linear-gradient(180deg, rgba(28, 21, 17, 0.95), rgba(18, 13, 11, 0.97));
        border: 1px solid rgba(251, 191, 36, 0.22);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.48), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        margin-bottom: 1rem;
    }
    .topbar-title {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
        color: #FFFBEB;
    }
    .topbar-sub {
        font-size: 0.89rem;
        color: #B8A89E;
        margin: 0.2rem 0 0 0;
    }
    .chip-row { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
    .chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        border: 1px solid rgba(245, 158, 11, 0.42);
        background: rgba(245, 158, 11, 0.14);
        color: #FCD34D;
    }
    .chip-ok {
        border-color: rgba(20, 184, 166, 0.45);
        background: rgba(20, 184, 166, 0.14);
        color: #5EEAD4;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, rgba(28, 21, 17, 0.92), rgba(18, 13, 11, 0.96));
        border: 1px solid rgba(251, 191, 36, 0.16);
        border-radius: 14px;
        padding: 0.95rem 1.15rem;
    }
    div[data-testid="stMetricLabel"] {
        color: #B8A89E !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        color: #FFFBEB !important;
    }

    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] > div {
        background: #140F0D !important;
        border: 1px solid rgba(251, 191, 36, 0.22) !important;
        border-radius: 11px !important;
        color: #FDF8F5 !important;
    }
    .stTextInput input:focus {
        border-color: #F59E0B !important;
        box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.2) !important;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #D97706 0%, #EA580C 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(253, 224, 71, 0.35) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        height: 2.85rem;
        box-shadow: 0 10px 28px rgba(217, 119, 6, 0.32);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #16110F;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(251, 191, 36, 0.16);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #B8A89E;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(245, 158, 11, 0.18) !important;
        color: #FEF3C7 !important;
        border: 1px solid rgba(251, 191, 36, 0.45) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    .lesson-card {
        background: linear-gradient(180deg, rgba(28, 21, 17, 0.9), rgba(17, 13, 11, 0.96));
        border: 1px solid rgba(251, 191, 36, 0.18);
        border-left: 4px solid #F59E0B;
        border-radius: 15px;
        padding: 1.35rem 1.55rem;
        margin-bottom: 0.9rem;
        line-height: 1.72;
    }
    .topic-tag {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        padding: 0.3rem 0.7rem;
        margin: 0.2rem;
        border-radius: 8px;
        background: rgba(234, 88, 12, 0.16);
        border: 1px solid rgba(251, 146, 60, 0.36);
        color: #FDBA74;
    }
    .footer-credit {
        text-align: center;
        color: #8C7B72;
        font-size: 0.82rem;
        padding-top: 0.5rem;
    }
    .footer-credit strong { color: #E7D8CE; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Cached Graph & Animated Topology
# ---------------------------------------------------------
@st.cache_resource
def get_teaching_graph():
    return build_teaching_graph()


TEACHING_NODES = [
    ("01", "Context", "Level & Profile"),
    ("02", "Explainer", "Concept Breakdown"),
    ("03", "Architect", "Learning Roadmap"),
    ("04", "Tracker", "Progress & Notes"),
]


def render_lesson_graph_svg(active_idx: int = -1, all_done: bool = False, level_label: str = "beginner"):
    coords = [(135, 86), (385, 86), (635, 86), (885, 86)]

    edges_svg = []
    for i in range(len(coords) - 1):
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        mx = (x1 + x2) / 2
        done_edge = all_done or i < active_idx
        active_edge = i == active_idx - 1
        stroke = "#14B8A6" if done_edge else ("#F59E0B" if active_edge else "#332620")
        width = "3" if (done_edge or active_edge) else "2"
        dash = 'stroke-dasharray="6 6"' if active_edge else ""
        path_d = f"M {x1+82} {y1} C {mx} {y1-18}, {mx} {y2+18}, {x2-82} {y2}"
        edges_svg.append(
            f'<path d="{path_d}" fill="none" stroke="{stroke}" stroke-width="{width}" {dash}/>'
        )
        if active_edge:
            edges_svg.append(
                f'<circle r="4.5" fill="#FDE047">'
                f'<animateMotion dur="1.05s" repeatCount="indefinite" path="{path_d}"/>'
                f'</circle>'
            )

    nodes_svg = []
    for i, (code, label, role) in enumerate(TEACHING_NODES):
        x, y = coords[i]
        is_done = all_done or i < active_idx
        is_active = i == active_idx

        stroke = "#14B8A6" if is_done else ("#F59E0B" if is_active else "#3A2C25")
        fill = "url(#doneGrad)" if is_done else ("url(#activeGrad)" if is_active else "url(#idleGrad)")
        badge = "READY" if is_done else ("BUILDING" if is_active else "STANDBY")
        badge_color = "#5EEAD4" if is_done else ("#FCD34D" if is_active else "#8C7B72")

        glow = ""
        if is_active:
            glow = (
                f'<rect x="{x-86}" y="{y-46}" width="172" height="92" rx="16" '
                f'fill="none" stroke="#F59E0B" stroke-width="1.5" opacity="0.65">'
                f'<animate attributeName="opacity" values="0.25;0.95;0.25" dur="1.5s" repeatCount="indefinite"/>'
                f'</rect>'
            )

        nodes_svg.append(
            f"""
            {glow}
            <rect x="{x-82}" y="{y-42}" width="164" height="84" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
            <text x="{x-66}" y="{y-19}" fill="{badge_color}" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700">STAGE {code} · {badge}</text>
            <text x="{x-66}" y="{y+2}" fill="#FFFBEB" font-family="Inter, sans-serif" font-size="14" font-weight="700">{label}</text>
            <text x="{x-66}" y="{y+22}" fill="#B8A89E" font-family="Inter, sans-serif" font-size="11">{role}</text>
            """
        )

    safe_level = html.escape(level_label.upper())
    html_doc = f"""
    <!doctype html>
    <html>
    <head>
      <style>
        body {{ margin: 0; background: transparent; overflow: hidden; }}
        .wrap {{
          border: 1px solid rgba(251, 191, 36, 0.18);
          border-radius: 16px;
          background: linear-gradient(180deg, rgba(24, 18, 15, 0.96), rgba(14, 10, 9, 0.98));
          padding: 10px 14px;
        }}
        .meta {{
          display: flex;
          justify-content: space-between;
          font-family: 'JetBrains Mono', monospace;
          font-size: 11px;
          color: #8C7B72;
          padding: 0 6px 4px 6px;
        }}
        svg {{ width: 100%; height: 158px; display: block; }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <div class="meta">
          <span>CURRICULUM GRAPH PIPELINE</span>
          <span>TARGET TIER: {safe_level}</span>
        </div>
        <svg viewBox="0 0 1020 172" preserveAspectRatio="xMidYMid meet">
          <defs>
            <linearGradient id="idleGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#1E1714"/>
              <stop offset="100%" stop-color="#130E0C"/>
            </linearGradient>
            <linearGradient id="activeGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#451A03"/>
              <stop offset="100%" stop-color="#431407"/>
            </linearGradient>
            <linearGradient id="doneGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#042F2E"/>
              <stop offset="100%" stop-color="#14110F"/>
            </linearGradient>
          </defs>
          {''.join(edges_svg)}
          {''.join(nodes_svg)}
        </svg>
      </div>
    </body>
    </html>
    """
    components.html(html_doc, height=190)


def main():
    graph = get_teaching_graph()
    has_result = "learning_result" in st.session_state
    active_result = st.session_state.get("learning_result", {})
    current_level = active_result.get("level", st.session_state.get("last_level", "beginner"))

    # Sidebar
    with st.sidebar:
        st.markdown("### 🎓 Teaching Studio")
        st.caption("Adaptive Curriculum · LangGraph")
        st.divider()

        st.markdown("**Quick Topics**")
        for idx, sample in enumerate(
            [
                "Machine Learning",
                "LangGraph Multi-Agent Systems",
                "Transformer Attention",
            ]
        ):
            if st.button(sample, key=f"teach_sample_{idx}", use_container_width=True):
                st.session_state["preset_topic"] = sample
                st.rerun()

        st.divider()
        st.caption("Developed by **Rajarshi Yadav**")

    # Top Header
    st.markdown(
        f"""
        <div class="topbar">
          <div>
            <h1 class="topbar-title">AI Teaching Assistant</h1>
            <p class="topbar-sub">Understand concepts, generate structured roadmaps, and track mastery across sessions.</p>
          </div>
          <div class="chip-row">
            <span class="chip">ADAPTIVE TUTOR</span>
            <span class="chip {'chip-ok' if has_result else ''}">{'LESSON READY' if has_result else 'IDLE'}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    graph_slot = st.empty()
    with graph_slot.container():
        render_lesson_graph_svg(active_idx=-1, all_done=has_result, level_label=current_level)

    # Learning Session Form
    default_learner = st.session_state.get("last_learner", "Rajarshi Yadav")
    default_topic = st.session_state.pop("preset_topic", st.session_state.get("last_topic", ""))

    with st.form("learning_form"):
        c1, c2, c3 = st.columns([1.2, 2.0, 1.0])
        with c1:
            learner_name = st.text_input("Learner Name", value=default_learner, placeholder="Enter your name")
        with c2:
            topic = st.text_input("Topic to Master", value=default_topic, placeholder="Example: Machine Learning")
        with c3:
            level = st.selectbox("Learning Level", ["beginner", "intermediate", "advanced"])

        submitted = st.form_submit_button("Start Learning Session", type="primary", use_container_width=True)

    if submitted:
        if not learner_name.strip():
            st.error("Please enter your name.")
        elif not topic.strip():
            st.error("Please enter a learning topic.")
        else:
            status_slot = st.empty()
            try:
                with graph_slot.container():
                    render_lesson_graph_svg(active_idx=0, level_label=level)
                status_slot.caption("01/04 Calibrating learner profile and difficulty tier...")
                time.sleep(0.18)

                with graph_slot.container():
                    render_lesson_graph_svg(active_idx=1, level_label=level)
                status_slot.caption("02/04 Generating concept explanation and roadmap...")

                result = graph.invoke(
                    {
                        "learner_name": learner_name.strip(),
                        "topic": topic.strip(),
                        "level": level,
                    }
                )

                for stage_idx, msg in [
                    (2, "03/04 Structuring milestone roadmap..."),
                    (3, "04/04 Recording session history & telemetry..."),
                ]:
                    with graph_slot.container():
                        render_lesson_graph_svg(active_idx=stage_idx, level_label=level)
                    status_slot.caption(msg)
                    time.sleep(0.18)

                result["level"] = level
                st.session_state["learning_result"] = result
                st.session_state["last_learner"] = learner_name.strip()
                st.session_state["last_topic"] = topic.strip()
                st.session_state["last_level"] = level

                with graph_slot.container():
                    render_lesson_graph_svg(active_idx=-1, all_done=True, level_label=level)
                status_slot.success("Your learning session is ready.")

            except Exception as error:
                with graph_slot.container():
                    render_lesson_graph_svg(active_idx=-1, all_done=False, level_label=level)
                st.error(f"Something went wrong while generating your lesson: {error}")

    # Results Workspace
    if "learning_result" in st.session_state:
        result = st.session_state["learning_result"]
        progress = result["progress"]

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Sessions", progress["total_sessions"])
        m2.metric("Unique Topics", progress["unique_topics"])
        m3.metric("Latest Topic", progress["latest_topic"] or "None")

        tab_lesson, tab_roadmap, tab_history = st.tabs(
            ["📘 Concept Explanation", "🗺️ Learning Roadmap", "📚 Progress & History"]
        )

        with tab_lesson:
            explanation = result.get("explanation", "")
            roadmap = result.get("learning_plan", "")
            export_md = f"# {result.get('topic', 'Lesson')}\n\n## Explanation\n\n{explanation}\n\n## Roadmap\n\n{roadmap}\n"
            st.download_button(
                "Download Lesson Notes (.md)",
                data=export_md,
                file_name="learning_session.md",
                mime="text/markdown",
            )
            st.markdown(f'<div class="lesson-card">{explanation}</div>', unsafe_allow_html=True)

        with tab_roadmap:
            st.markdown(
                f'<div class="lesson-card">{result.get("learning_plan", "")}</div>',
                unsafe_allow_html=True,
            )

        with tab_history:
            topics = progress.get("topics", [])
            if topics:
                tags = "".join(f'<span class="topic-tag">{html.escape(str(t))}</span>' for t in topics)
                st.markdown(f"**Topics Covered**<br>{tags}", unsafe_allow_html=True)
            else:
                st.info("No learning topics recorded yet.")

            st.markdown("#### Session History")
            history = progress.get("session_history", [])
            if history:
                for session in history:
                    with st.expander(f"{session['topic']} — {session['level'].title()}"):
                        st.caption(f"Session ID: {session['id']} · Date: {session['created_at']}")
                        st.markdown(session["session_notes"])
            else:
                st.info("Your learning history will appear here.")

    st.divider()
    st.markdown(
        '<div class="footer-credit"><strong>AI Teaching Assistant</strong> · Developed by <strong>Rajarshi Yadav</strong></div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()