import time
import streamlit as st

from src.llm.llm_client import LLMClient
from src.agents.planner_agent import PlannerAgent
from src.agents.executor_agent import ExecutorAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.services.workflow_service import WorkflowService

from src.tools.tool_registry import ToolRegistry
from src.tools.calculator_tool import CalculatorTool
from src.tools.file_tool import FileTool
from src.tools.text_tool import TextTool


# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Autonomous Workflow Agent • Rajarshi Yadav",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------
# Custom CSS & Next-Level Animations
# Palette: Obsidian (#0b0c10), Molten Amber (#f59e0b),
#          Solar Coral (#f43f5e), Warm Slate (#16181f)
# ---------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
    --bg-obsidian: #0b0c10;
    --card-slate: rgba(22, 24, 31, 0.78);
    --amber-core: #f59e0b;
    --amber-glow: rgba(245, 158, 11, 0.35);
    --coral-accent: #f43f5e;
    --emerald-ok: #10b981;
    --border-subtle: rgba(245, 158, 11, 0.18);
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
}

/* Global App Background with Animated Warm Aurora Grid */
.stApp {
    background-color: var(--bg-obsidian);
    background-image:
        radial-gradient(circle at 12% 18%, rgba(245, 158, 11, 0.12) 0%, transparent 40%),
        radial-gradient(circle at 88% 82%, rgba(244, 63, 94, 0.10) 0%, transparent 42%),
        linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 38px 38px, 38px 38px;
    color: var(--text-main);
    font-family: 'Space Grotesk', sans-serif;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header {visibility: hidden;}

/* Keyframe Animations */
@keyframes slideReveal {
    0% { opacity: 0; transform: translateY(20px) scale(0.98); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes pulseRing {
    0% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.7); }
    70% { transform: scale(1.0); box-shadow: 0 0 0 14px rgba(245, 158, 11, 0); }
    100% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
}

@keyframes travelBeam {
    0% { background-position: 200% center; }
    100% { background-position: -200% center; }
}

@keyframes spinOrbit {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

@keyframes spinOrbitReverse {
    0% { transform: rotate(360deg); }
    100% { transform: rotate(0deg); }
}

/* Hero Banner */
.hero-shell {
    position: relative;
    padding: 2rem 2.2rem;
    border-radius: 20px;
    background: linear-gradient(135deg, rgba(28, 25, 23, 0.92), rgba(15, 17, 23, 0.95));
    border: 1px solid var(--border-subtle);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(245, 158, 11, 0.25);
    margin-bottom: 1.5rem;
    overflow: hidden;
    animation: slideReveal 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.45);
    color: #fbbf24;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--amber-core);
    animation: pulseRing 2s infinite;
}

.hero-title {
    font-size: 2.35rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #ffffff 0%, #fbbf24 50%, #fb7185 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    color: var(--text-muted);
    font-size: 1.02rem;
    margin-top: 0.5rem;
    max-width: 720px;
}

/* Animated Pipeline Flow Strip */
.pipeline-track {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 1.4rem;
    padding: 0.9rem 1.2rem;
    background: rgba(11, 12, 16, 0.65);
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

.pipe-node {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.85rem;
    font-weight: 600;
    color: #f8fafc;
    white-space: nowrap;
}

.pipe-line {
    flex: 1;
    height: 3px;
    border-radius: 99px;
    background: linear-gradient(90deg, rgba(245,158,11,0.1), #f59e0b, #f43f5e, rgba(244,63,94,0.1));
    background-size: 200% auto;
    animation: travelBeam 2.6s linear infinite;
}

/* Custom Orbital Loader */
.orbital-box {
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 1.2rem 1.5rem;
    border-radius: 16px;
    background: rgba(24, 21, 18, 0.9);
    border: 1px solid rgba(245, 158, 11, 0.4);
    margin: 1rem 0;
}

.orbital-spinner {
    position: relative;
    width: 48px;
    height: 48px;
    flex-shrink: 0;
}

.orbit-outer {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 3px solid transparent;
    border-top-color: #f59e0b;
    border-right-color: #f43f5e;
    animation: spinOrbit 1.1s linear infinite;
}

.orbit-inner {
    position: absolute;
    inset: 9px;
    border-radius: 50%;
    border: 3px solid transparent;
    border-bottom-color: #fbbf24;
    border-left-color: #fb7185;
    animation: spinOrbitReverse 0.8s linear infinite;
}

/* Text Area Styling */
div[data-testid="stTextArea"] textarea {
    background-color: rgba(17, 19, 25, 0.92) !important;
    border: 1px solid rgba(245, 158, 11, 0.28) !important;
    border-radius: 14px !important;
    color: #f8fafc !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.98rem !important;
    padding: 14px !important;
    transition: all 0.25s ease;
}

div[data-testid="stTextArea"] textarea:focus {
    border-color: #f59e0b !important;
    box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.22) !important;
}

/* Primary Action Button */
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #f59e0b 0%, #f43f5e 100%) !important;
    color: #0b0c10 !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.72rem 1.4rem !important;
    box-shadow: 0 8px 24px rgba(245, 158, 11, 0.28) !important;
    transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
}

div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) scale(1.01);
    box-shadow: 0 12px 30px rgba(244, 63, 94, 0.38) !important;
}

/* Metric KPI Cards */
.kpi-card {
    background: var(--card-slate);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1.2rem 1.3rem;
    text-align: left;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    animation: slideReveal 0.5s ease forwards;
}

.kpi-card:hover {
    transform: translateY(-4px);
    border-color: rgba(245, 158, 11, 0.55);
    box-shadow: 0 10px 26px rgba(245, 158, 11, 0.14);
}

.kpi-label {
    color: var(--text-muted);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
}

.kpi-value {
    font-size: 2rem;
    font-weight: 700;
    margin-top: 0.25rem;
    font-family: 'JetBrains Mono', monospace;
}

/* Expander Cards */
div[data-testid="stExpander"] {
    background: rgba(20, 22, 29, 0.85) !important;
    border: 1px solid rgba(245, 158, 11, 0.2) !important;
    border-radius: 14px !important;
    margin-bottom: 0.65rem;
    transition: border-color 0.25s ease;
}

div[data-testid="stExpander"]:hover {
    border-color: rgba(245, 158, 11, 0.5) !important;
}

/* Progress Bar */
.rate-track {
    width: 100%;
    height: 12px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
    margin: 0.7rem 0 1rem 0;
}

.rate-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #f59e0b, #10b981);
    transition: width 1s cubic-bezier(0.22, 1, 0.36, 1);
}

/* Section Headers */
.section-head {
    font-size: 1.25rem;
    font-weight: 700;
    color: #fbbf24;
    margin: 1.2rem 0 0.7rem 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Developer Footer */
.dev-footer {
    margin-top: 2.5rem;
    padding: 1.1rem;
    border-top: 1px solid rgba(245, 158, 11, 0.18);
    text-align: center;
    color: #94a3b8;
    font-size: 0.86rem;
}

.dev-footer strong {
    color: #fbbf24;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# Initialize Agent Service
# ---------------------------------------------------------
@st.cache_resource
def initialize_agent():
    llm = LLMClient()

    registry = ToolRegistry()
    registry.register("calculator", CalculatorTool())
    registry.register("file", FileTool())
    registry.register("text", TextTool())

    planner = PlannerAgent(llm)
    executor = ExecutorAgent(registry)
    evaluator = EvaluatorAgent()

    return WorkflowService(
        planner=planner,
        executor=executor,
        evaluator=evaluator,
    )


# ---------------------------------------------------------
# Hero Banner & Animated Pipeline
# ---------------------------------------------------------
st.markdown(
    """
    <div class="hero-shell">
        <div class="hero-badge"><span class="status-dot"></span> Autonomous Core Active</div>
        <h1 class="hero-title">⚡ Autonomous Workflow Agent</h1>
        <p class="hero-sub">
            Describe your objective in natural language. The engine decomposes tasks, invokes specialized tools, executes sequentially, and evaluates every outcome.
        </p>
        <div class="pipeline-track">
            <div class="pipe-node">🧠 PLANNER</div>
            <div class="pipe-line"></div>
            <div class="pipe-node">⚙️ EXECUTOR</div>
            <div class="pipe-line"></div>
            <div class="pipe-node">📊 EVALUATOR</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Goal Definition Section
# ---------------------------------------------------------
st.markdown('<div class="section-head">🎯 Define Your Objective</div>', unsafe_allow_html=True)

goal = st.text_area(
    "What would you like the agent to accomplish?",
    placeholder="Example: Calculate 125 * 8, then create a text file containing the result.",
    height=120,
    label_visibility="collapsed",
)

run_button = st.button(
    "🚀 Launch Autonomous Workflow",
    type="primary",
    use_container_width=True,
)


# ---------------------------------------------------------
# Execution Flow with Orbital Animation
# ---------------------------------------------------------
if run_button:
    if not goal.strip():
        st.warning("Please enter a workflow goal before launching.")
    else:
        loader_slot = st.empty()
        try:
            loader_slot.markdown(
                """
                <div class="orbital-box">
                    <div class="orbital-spinner">
                        <div class="orbit-outer"></div>
                        <div class="orbit-inner"></div>
                    </div>
                    <div>
                        <div style="font-weight:700; color:#fbbf24; font-size:1.05rem;">
                            Orchestrating Autonomous Agents...
                        </div>
                        <div style="color:#94a3b8; font-size:0.9rem;">
                            Planning subtasks • Dispatching tools • Evaluating results
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            service = initialize_agent()
            result = service.run(goal)
            time.sleep(0.3)
            loader_slot.empty()

            plan = result["plan"]
            execution = result["execution"]
            evaluation = result["evaluation"]

            st.success("Workflow execution finished!")

            # KPI Telemetry Cards
            st.markdown('<div class="section-head">📈 Execution Telemetry</div>', unsafe_allow_html=True)
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Total Tasks</div>
                        <div class="kpi-value" style="color:#f8fafc;">{execution['total_tasks']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Successful</div>
                        <div class="kpi-value" style="color:#10b981;">{execution['successful_tasks']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col3:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Failed</div>
                        <div class="kpi-value" style="color:#f43f5e;">{execution['failed_tasks']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col4:
                st.markdown(
                    f"""
                    <div class="kpi-card">
                        <div class="kpi-label">Success Rate</div>
                        <div class="kpi-value" style="color:#fbbf24;">{evaluation['success_rate']}%</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown(
                f"""
                <div class="rate-track">
                    <div class="rate-fill" style="width: {evaluation['success_rate']}%;"></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Tabbed Results Workspace
            tab_plan, tab_exec, tab_eval, tab_raw = st.tabs(
                ["📋 Workflow Plan", "⚙️ Execution Results", "📊 Evaluation Report", "📄 Full JSON"]
            )

            with tab_plan:
                for task in plan["tasks"]:
                    with st.expander(f"Task {task['task_id']}: {task['description']}"):
                        st.markdown(f"**Tool:** `{task['tool_name']}`")
                        st.json(task["input_data"])

            with tab_exec:
                for task in execution["results"]:
                    status_icon = "✅ Success" if task["success"] else "❌ Failed"
                    with st.expander(f"Task {task['task_id']} — {status_icon}"):
                        st.write(task["description"])
                        st.markdown(f"**Tool:** `{task['tool_name']}` &nbsp;|&nbsp; **Attempts:** `{task['attempts']}`")
                        if task["success"]:
                            st.json(task["output"])
                        else:
                            st.error(task["error"])

            with tab_eval:
                st.markdown(f"**Status:** `{evaluation['status']}`")
                st.info(evaluation["feedback"])
                if evaluation["failed_details"]:
                    st.warning("Some tasks need attention.")
                    st.json(evaluation["failed_details"])

            with tab_raw:
                st.json(result)

        except Exception as exc:
            loader_slot.empty()
            st.error(f"Workflow execution failed: {exc}")
            st.info(
                "Check whether Ollama is running and the configured model is available."
            )


# ---------------------------------------------------------
# Developer Credit Footer
# ---------------------------------------------------------
st.markdown(
    """
    <div class="dev-footer">
        Engineered & Designed by <strong>Rajarshi Yadav</strong> &nbsp;•&nbsp;
        Built with Python • Ollama • Pydantic • Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)