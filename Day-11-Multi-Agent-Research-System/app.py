import json
import time
import streamlit as st
import streamlit.components.v1 as components

from src.graph.workflow import run_research


st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# Theme & Precision Telemetry CSS
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #F1F5F9;
    }

    header[data-testid="stHeader"] {
        background: rgba(6, 9, 17, 0.85) !important;
        backdrop-filter: blur(14px);
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }
    header[data-testid="stHeader"] * { color: #CBD5E1 !important; }
    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #0EA5E9, #6366F1, #10B981) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(ellipse 65% 40% at 50% -8%, rgba(56, 189, 248, 0.16), transparent 70%),
            radial-gradient(ellipse 45% 35% at 90% 15%, rgba(99, 102, 241, 0.12), transparent 65%),
            #060911;
    }

    .block-container {
        max-width: 1520px;
        padding-top: 1.75rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B101D 0%, #060911 100%) !important;
        border-right: 1px solid rgba(148, 163, 184, 0.14);
    }

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        padding: 1.15rem 1.5rem;
        border-radius: 16px;
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.92), rgba(9, 14, 26, 0.95));
        border: 1px solid rgba(148, 163, 184, 0.18);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        margin-bottom: 1rem;
    }
    .topbar-title {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
        color: #F8FAFC;
    }
    .topbar-sub {
        font-size: 0.88rem;
        color: #94A3B8;
        margin: 0.2rem 0 0 0;
    }
    .chip-row { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
    .chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        border: 1px solid rgba(56, 189, 248, 0.35);
        background: rgba(14, 165, 233, 0.12);
        color: #7DD3FC;
    }
    .chip-ok {
        border-color: rgba(16, 185, 129, 0.4);
        background: rgba(16, 185, 129, 0.12);
        color: #34D399;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.88), rgba(10, 15, 28, 0.92));
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 0.95rem 1.15rem;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        color: #F8FAFC !important;
    }

    .stTextArea textarea {
        background: #0A0F1C !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 12px !important;
        color: #F8FAFC !important;
        font-size: 0.95rem !important;
    }
    .stTextArea textarea:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.18) !important;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #0284C7 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(125, 211, 252, 0.4) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        height: 2.85rem;
        box-shadow: 0 10px 28px rgba(2, 132, 199, 0.35);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #0C1220;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.15);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #94A3B8;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(56, 189, 248, 0.16) !important;
        color: #E0F2FE !important;
        border: 1px solid rgba(56, 189, 248, 0.4) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    .surface-card {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.85), rgba(10, 15, 28, 0.92));
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 14px;
        padding: 1.15rem 1.3rem;
        margin-bottom: 0.75rem;
    }
    .footer-credit {
        text-align: center;
        color: #64748B;
        font-size: 0.82rem;
        padding-top: 0.5rem;
    }
    .footer-credit strong { color: #CBD5E1; }
    </style>
    """,
    unsafe_allow_html=True,
)

NODES = [
    ("planner", "01", "Planner", "LLM Graph"),
    ("research", "02", "Researcher", "Ollama RAG"),
    ("analysis", "03", "Analyst", "Python Logic"),
    ("writer", "04", "Writer", "Synthesis"),
    ("reviewer", "05", "Reviewer", "Quality Gate"),
]


def render_topology_svg(active_idx: int = -1, all_done: bool = False, elapsed_s: float | None = None):
    coords = [
        (110, 92),
        (315, 92),
        (520, 92),
        (725, 92),
        (930, 92),
    ]

    edges_svg = []
    for i in range(len(coords) - 1):
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        mx = (x1 + x2) / 2
        done_edge = all_done or i < active_idx
        active_edge = i == active_idx - 1
        stroke = "#10B981" if done_edge else ("#38BDF8" if active_edge else "#1E293B")
        width = "3" if (done_edge or active_edge) else "2"
        dash = 'stroke-dasharray="6 6"' if active_edge else ""
        edges_svg.append(
            f'<path d="M {x1+62} {y1} C {mx} {y1-22}, {mx} {y2+22}, {x2-62} {y2}" '
            f'fill="none" stroke="{stroke}" stroke-width="{width}" {dash}/>'
        )
        if active_edge:
            edges_svg.append(
                f'<circle r="4.5" fill="#7DD3FC">'
                f'<animateMotion dur="1.1s" repeatCount="indefinite" '
                f'path="M {x1+62} {y1} C {mx} {y1-22}, {mx} {y2+22}, {x2-62} {y2}"/>'
                f'</circle>'
            )

    nodes_svg = []
    for i, (_, code, label, role) in enumerate(NODES):
        x, y = coords[i]
        is_done = all_done or i < active_idx
        is_active = i == active_idx

        stroke = "#10B981" if is_done else ("#38BDF8" if is_active else "#243049")
        fill = "url(#doneGrad)" if is_done else ("url(#activeGrad)" if is_active else "url(#idleGrad)")
        badge = "DONE" if is_done else ("RUNNING" if is_active else "QUEUED")
        badge_color = "#34D399" if is_done else ("#7DD3FC" if is_active else "#64748B")

        glow = ""
        if is_active:
            glow = (
                f'<rect x="{x-66}" y="{y-48}" width="132" height="96" rx="16" '
                f'fill="none" stroke="#38BDF8" stroke-width="1.5" opacity="0.55">'
                f'<animate attributeName="opacity" values="0.2;0.85;0.2" dur="1.6s" repeatCount="indefinite"/>'
                f'</rect>'
            )

        nodes_svg.append(
            f"""
            {glow}
            <rect x="{x-62}" y="{y-44}" width="124" height="88" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
            <text x="{x-48}" y="{y-21}" fill="{badge_color}" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700">NODE {code} · {badge}</text>
            <text x="{x-48}" y="{y+2}" fill="#F8FAFC" font-family="Inter, sans-serif" font-size="14" font-weight="700">{label}</text>
            <text x="{x-48}" y="{y+22}" fill="#94A3B8" font-family="Inter, sans-serif" font-size="11">{role}</text>
            """
        )

    timing_text = f"Last run: {elapsed_s:.1f}s" if elapsed_s is not None else "Graph idle"
    html = f"""
    <!doctype html>
    <html>
    <head>
      <style>
        body {{ margin: 0; background: transparent; overflow: hidden; }}
        .wrap {{
          border: 1px solid rgba(148, 163, 184, 0.16);
          border-radius: 16px;
          background: linear-gradient(180deg, rgba(11, 17, 32, 0.96), rgba(7, 11, 22, 0.98));
          padding: 10px 14px;
          box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
        }}
        .meta {{
          display: flex;
          justify-content: space-between;
          font-family: 'JetBrains Mono', monospace;
          font-size: 11px;
          color: #64748B;
          padding: 0 6px 4px 6px;
        }}
        svg {{ width: 100%; height: 165px; display: block; }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <div class="meta">
          <span>LANGGRAPH EXECUTION TOPOLOGY</span>
          <span>{timing_text}</span>
        </div>
        <svg viewBox="0 0 1040 180" preserveAspectRatio="xMidYMid meet">
          <defs>
            <linearGradient id="idleGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#11192C"/>
              <stop offset="100%" stop-color="#0B101D"/>
            </linearGradient>
            <linearGradient id="activeGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#0C2A44"/>
              <stop offset="100%" stop-color="#171E42"/>
            </linearGradient>
            <linearGradient id="doneGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#092B25"/>
              <stop offset="100%" stop-color="#0D1726"/>
            </linearGradient>
          </defs>
          {''.join(edges_svg)}
          {''.join(nodes_svg)}
        </svg>
      </div>
    </body>
    </html>
    """
    components.html(html, height=198)


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### 🔬 Research System")
    st.caption("LangGraph · Ollama · Local Orchestration")
    st.divider()

    st.markdown("**Active Model**")
    st.code("qwen2.5:0.5b", language="text")
    st.caption("Planner & Researcher use Ollama; Analysis, Writer, and Reviewer enforce Python rules.")
    st.divider()

    st.markdown("**Presets**")
    presets = [
        "Applications of Artificial Intelligence in Healthcare",
        "Autonomous Multi-Agent Systems in Enterprise Workflows",
        "Edge LLM Inference vs Cloud APIs in 2026",
    ]
    for idx, p in enumerate(presets):
        if st.button(p, key=f"preset_{idx}", use_container_width=True):
            st.session_state["preset_topic"] = p
            st.rerun()

    st.divider()
    st.caption("Developed by **Rajarshi Yadav** · Day 11 / 15 AI Agents")


# ---------------------------------------------------------
# Top Bar
# ---------------------------------------------------------
has_result = st.session_state.get("research_result") is not None
elapsed = st.session_state.get("research_elapsed")

st.markdown(
    f"""
    <div class="topbar">
      <div>
        <h1 class="topbar-title">Multi-Agent Research System</h1>
        <p class="topbar-sub">Five-node autonomous graph converting raw topics into audited reports.</p>
      </div>
      <div class="chip-row">
        <span class="chip">OLLAMA · QWEN2.5</span>
        <span class="chip {'chip-ok' if has_result else ''}">{'REPORT READY' if has_result else 'STANDBY'}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

topo_slot = st.empty()
with topo_slot.container():
    render_topology_svg(active_idx=-1, all_done=has_result, elapsed_s=elapsed)


# ---------------------------------------------------------
# Prompt Composer
# ---------------------------------------------------------
default_topic = st.session_state.pop("preset_topic", st.session_state.get("research_topic", ""))

with st.form("research_form"):
    c_in, c_btn = st.columns([4.2, 1.1], vertical_alignment="bottom")
    with c_in:
        topic = st.text_area(
            "Research Topic",
            value=default_topic,
            placeholder="Example: Applications of Artificial Intelligence in Healthcare",
            height=78,
        )
    with c_btn:
        submitted = st.form_submit_button("Run Graph", type="primary", use_container_width=True)


# ---------------------------------------------------------
# Execution with Animated Graph Transitions
# ---------------------------------------------------------
if submitted:
    if not topic.strip():
        st.warning("Enter a research topic first.")
    else:
        t0 = time.perf_counter()
        trace_box = st.empty()
        try:
            with topo_slot.container():
                render_topology_svg(active_idx=0)
            trace_box.caption("01/05 Planner decomposing topic into non-overlapping sub-tasks...")
            time.sleep(0.2)

            with topo_slot.container():
                render_topology_svg(active_idx=1)
            trace_box.caption("02/05 Researcher executing Ollama pass...")

            result = run_research(topic=topic.strip(), provider="ollama")

            for stage_idx, msg in [
                (2, "03/05 Analyst scoring evidence and extracting insights..."),
                (3, "04/05 Writer compiling structured markdown report..."),
                (4, "05/05 Reviewer verifying citations and quality gate..."),
            ]:
                with topo_slot.container():
                    render_topology_svg(active_idx=stage_idx)
                trace_box.caption(msg)
                time.sleep(0.2)

            elapsed = time.perf_counter() - t0
            st.session_state["research_result"] = result
            st.session_state["research_topic"] = topic.strip()
            st.session_state["research_elapsed"] = elapsed

            with topo_slot.container():
                render_topology_svg(active_idx=-1, all_done=True, elapsed_s=elapsed)
            trace_box.success(f"Completed in {elapsed:.1f}s.")
        except Exception as error:
            with topo_slot.container():
                render_topology_svg(active_idx=-1, all_done=False)
            st.error(f"Workflow failed: {error}")


# ---------------------------------------------------------
# Results Deck
# ---------------------------------------------------------
result = st.session_state.get("research_result")
if result:
    plan = result.get("research_plan", [])
    insights = result.get("key_insights", [])
    findings = result.get("research_findings", [])
    analysis = result.get("analysis", "")
    approved = result.get("review_approved", False)
    revisions = result.get("revision_count", 0)
    feedback = result.get("review_feedback", "No reviewer feedback available.")
    report = result.get("final_report", result.get("report", ""))

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Tasks Planned", len(plan))
    k2.metric("Key Insights", len(insights))
    k3.metric("Revisions", revisions)
    k4.metric("Quality Gate", "PASSED" if approved else "FLAGGED")

    t_report, t_trace, t_audit, t_raw = st.tabs(
        ["Final Report", "Plan & Findings", "Quality Audit", "Raw State"]
    )

    with t_report:
        if report:
            st.download_button(
                "Download Report (.md)",
                data=report,
                file_name="research_report.md",
                mime="text/markdown",
                type="primary",
            )
            st.markdown(f'<div class="surface-card">{report}</div>', unsafe_allow_html=True)
        else:
            st.warning("No final report was generated.")

    with t_trace:
        col_l, col_r = st.columns([1, 1.3], gap="large")
        with col_l:
            st.markdown("#### Research Plan")
            for i, task in enumerate(plan, 1):
                st.markdown(f'<div class="surface-card"><strong>{i}.</strong> {task}</div>', unsafe_allow_html=True)
            st.markdown("#### Key Insights")
            for ins in insights:
                st.markdown(f'<div class="surface-card">{ins}</div>', unsafe_allow_html=True)
        with col_r:
            st.markdown("#### Evidence & Analysis")
            for i, f in enumerate(findings, 1):
                with st.expander(f"Finding {i}", expanded=(i == 1)):
                    st.markdown(f)
            if analysis:
                st.markdown(f'<div class="surface-card"><strong>Analysis</strong><br><br>{analysis}</div>', unsafe_allow_html=True)

    with t_audit:
        (st.success if approved else st.warning)(
            "Reviewer approved the output." if approved else "Reviewer flagged revisions."
        )
        st.markdown(f'<div class="surface-card">{feedback}</div>', unsafe_allow_html=True)

    with t_raw:
        st.json(json.loads(json.dumps(result, default=str)))

st.divider()
st.markdown(
    '<div class="footer-credit"><strong>Multi-Agent Research System</strong> · Developed by <strong>Rajarshi Yadav</strong></div>',
    unsafe_allow_html=True,
)