import html
import json
import time
import streamlit as st
import streamlit.components.v1 as components

from src.graph.workflow import RepositoryAnalysisWorkflow


# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="GitHub Repository Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# 2. CUSTOM CSS (NEON MINT / CYBER-TEAL COMMAND DECK)
# ==========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #ECFEFF;
    }

    header[data-testid="stHeader"] {
        background: rgba(5, 11, 13, 0.86) !important;
        backdrop-filter: blur(14px);
        border-bottom: 1px solid rgba(45, 212, 191, 0.14);
    }
    header[data-testid="stHeader"] * { color: #CCFBF1 !important; }
    div[data-testid="stDecoration"] {
        background: linear-gradient(90deg, #10B981, #06B6D4, #38BDF8) !important;
        height: 2px !important;
    }

    .stApp {
        background:
            radial-gradient(ellipse 65% 40% at 50% -8%, rgba(16, 185, 129, 0.16), transparent 70%),
            radial-gradient(ellipse 45% 35% at 92% 14%, rgba(6, 182, 212, 0.13), transparent 65%),
            #050B0D;
    }

    .block-container {
        max-width: 1520px;
        padding-top: 1.75rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #091418 0%, #050B0D 100%) !important;
        border-right: 1px solid rgba(45, 212, 191, 0.14);
    }

    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        padding: 1.15rem 1.55rem;
        border-radius: 16px;
        background: linear-gradient(180deg, rgba(11, 24, 29, 0.95), rgba(7, 15, 19, 0.97));
        border: 1px solid rgba(16, 185, 129, 0.25);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        margin-bottom: 1rem;
    }
    .topbar-title {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        margin: 0;
        color: #F0FDFA;
    }
    .topbar-sub {
        font-size: 0.89rem;
        color: #8BA8B0;
        margin: 0.2rem 0 0 0;
    }
    .chip-row { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
    .chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        border: 1px solid rgba(16, 185, 129, 0.42);
        background: rgba(16, 185, 129, 0.14);
        color: #6EE7B7;
    }
    .chip-cyan {
        border-color: rgba(6, 182, 212, 0.42);
        background: rgba(6, 182, 212, 0.14);
        color: #67E8F9;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, rgba(12, 26, 31, 0.92), rgba(7, 16, 20, 0.96));
        border: 1px solid rgba(45, 212, 191, 0.18);
        border-radius: 14px;
        padding: 0.95rem 1.15rem;
    }
    div[data-testid="stMetricLabel"] {
        color: #8BA8B0 !important;
        font-size: 0.72rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        color: #F0FDFA !important;
    }

    .stTextInput input {
        background: #081216 !important;
        border: 1px solid rgba(45, 212, 191, 0.24) !important;
        border-radius: 11px !important;
        color: #ECFEFF !important;
        height: 2.85rem;
    }
    .stTextInput input:focus {
        border-color: #10B981 !important;
        box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2) !important;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #059669 0%, #0891B2 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(110, 231, 183, 0.42) !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        height: 2.85rem;
        box-shadow: 0 10px 28px rgba(5, 150, 105, 0.34);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: #0A1519;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(45, 212, 191, 0.16);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #8BA8B0;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(16, 185, 129, 0.16) !important;
        color: #A7F3D0 !important;
        border: 1px solid rgba(16, 185, 129, 0.45) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    .surface-card {
        background: linear-gradient(180deg, rgba(12, 26, 31, 0.9), rgba(7, 15, 19, 0.96));
        border: 1px solid rgba(45, 212, 191, 0.18);
        border-left: 4px solid #10B981;
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 0.8rem;
    }
    .tree-pill {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        padding: 0.28rem 0.65rem;
        margin: 0.2rem;
        border-radius: 8px;
        background: rgba(6, 182, 212, 0.12);
        border: 1px solid rgba(34, 211, 238, 0.3);
        color: #A5F3FC;
    }
    .footer-credit {
        text-align: center;
        color: #5E7B84;
        font-size: 0.82rem;
        padding-top: 0.5rem;
    }
    .footer-credit strong { color: #CCFBF1; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# 3. WORKFLOW INITIALIZATION & GRAPH ANIMATION
# ==========================================================

@st.cache_resource
def get_workflow():
    return RepositoryAnalysisWorkflow()


REPO_STAGES = [
    ("01", "Metadata", "API & Stars"),
    ("02", "Tree Scan", "Files & Dirs"),
    ("03", "Deps", "Languages"),
    ("04", "Code LLM", "Ollama Audit"),
    ("05", "Report", "JSON Bundle"),
]


def render_repo_graph_svg(active_idx: int = -1, all_done: bool = False, repo_name: str = "IDLE"):
    coords = [(110, 88), (315, 88), (520, 88), (725, 88), (930, 88)]

    edges_svg = []
    for i in range(len(coords) - 1):
        x1, y1 = coords[i]
        x2, y2 = coords[i + 1]
        mx = (x1 + x2) / 2
        done_edge = all_done or i < active_idx
        active_edge = i == active_idx - 1
        stroke = "#22D3EE" if done_edge else ("#10B981" if active_edge else "#1A323A")
        width = "3" if (done_edge or active_edge) else "2"
        dash = 'stroke-dasharray="6 6"' if active_edge else ""
        path_d = f"M {x1+62} {y1} C {mx} {y1-18}, {mx} {y2+18}, {x2-62} {y2}"
        edges_svg.append(
            f'<path d="{path_d}" fill="none" stroke="{stroke}" stroke-width="{width}" {dash}/>'
        )
        if active_edge:
            edges_svg.append(
                f'<circle r="4.5" fill="#6EE7B7">'
                f'<animateMotion dur="1.05s" repeatCount="indefinite" path="{path_d}"/>'
                f'</circle>'
            )

    nodes_svg = []
    for i, (code, label, role) in enumerate(REPO_STAGES):
        x, y = coords[i]
        is_done = all_done or i < active_idx
        is_active = i == active_idx

        stroke = "#22D3EE" if is_done else ("#10B981" if is_active else "#1F3B44")
        fill = "url(#doneGrad)" if is_done else ("url(#activeGrad)" if is_active else "url(#idleGrad)")
        badge = "DONE" if is_done else ("SCANNING" if is_active else "QUEUED")
        badge_color = "#67E8F9" if is_done else ("#6EE7B7" if is_active else "#5E7B84")

        glow = ""
        if is_active:
            glow = (
                f'<rect x="{x-66}" y="{y-46}" width="132" height="92" rx="16" '
                f'fill="none" stroke="#10B981" stroke-width="1.5" opacity="0.65">'
                f'<animate attributeName="opacity" values="0.2;0.9;0.2" dur="1.5s" repeatCount="indefinite"/>'
                f'</rect>'
            )

        nodes_svg.append(
            f"""
            {glow}
            <rect x="{x-62}" y="{y-42}" width="124" height="84" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
            <text x="{x-48}" y="{y-19}" fill="{badge_color}" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700">STAGE {code} · {badge}</text>
            <text x="{x-48}" y="{y+2}" fill="#F0FDFA" font-family="Inter, sans-serif" font-size="14" font-weight="700">{label}</text>
            <text x="{x-48}" y="{y+22}" fill="#8BA8B0" font-family="Inter, sans-serif" font-size="11">{role}</text>
            """
        )

    safe_repo = html.escape(repo_name)
    html_doc = f"""
    <!doctype html>
    <html>
    <head>
      <style>
        body {{ margin: 0; background: transparent; overflow: hidden; }}
        .wrap {{
          border: 1px solid rgba(45, 212, 191, 0.2);
          border-radius: 16px;
          background: linear-gradient(180deg, rgba(9, 21, 26, 0.96), rgba(5, 12, 15, 0.98));
          padding: 10px 14px;
        }}
        .meta {{
          display: flex;
          justify-content: space-between;
          font-family: 'JetBrains Mono', monospace;
          font-size: 11px;
          color: #5E7B84;
          padding: 0 6px 4px 6px;
        }}
        svg {{ width: 100%; height: 158px; display: block; }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <div class="meta">
          <span>REPO GRAPH SCANNER</span>
          <span>TARGET: {safe_repo}</span>
        </div>
        <svg viewBox="0 0 1040 174" preserveAspectRatio="xMidYMid meet">
          <defs>
            <linearGradient id="idleGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#0D1D22"/>
              <stop offset="100%" stop-color="#081216"/>
            </linearGradient>
            <linearGradient id="activeGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#064E3B"/>
              <stop offset="100%" stop-color="#083344"/>
            </linearGradient>
            <linearGradient id="doneGrad" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#083344"/>
              <stop offset="100%" stop-color="#0B1E26"/>
            </linearGradient>
          </defs>
          {''.join(edges_svg)}
          {''.join(nodes_svg)}
        </svg>
      </div>
    </body>
    </html>
    """
    components.html(html_doc, height=192)


# ==========================================================
# 4. DISPLAY FUNCTIONS
# ==========================================================

def display_metrics(report):
    repository = report.get("repository", {})
    structure = report.get("structure", {})

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("⭐ Stars", repository.get("stars", 0))
    col2.metric("🍴 Forks", repository.get("forks", 0))
    col3.metric("📁 Files", structure.get("total_files", 0))
    col4.metric("📂 Directories", structure.get("total_directories", 0))


def display_repository_info(repository):
    full_name = repository.get("full_name", "Unknown")
    html_url = repository.get("html_url", "")
    desc = html.escape(str(repository.get("description") or "No description available."))
    link_html = (
        f'<a href="{html.escape(html_url)}" target="_blank" style="color:#6EE7B7;text-decoration:none;font-weight:700;">{html.escape(full_name)}</a>'
        if html_url
        else html.escape(full_name)
    )

    st.markdown(
        f'<div class="surface-card">'
        f'<div style="font-size:1.05rem;"><strong>Repository:</strong> {link_html}</div>'
        f'<div style="color:#B8CFD6;margin-top:6px;"><strong>Description:</strong> {desc}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Primary Language", repository.get("language") or "Unknown")
    col2.metric("Default Branch", repository.get("default_branch", "Unknown"))
    col3.metric("Open Issues", repository.get("open_issues", 0))


def display_structure(structure):
    col1, col2 = st.columns(2)
    col1.metric("Total Files", structure.get("total_files", 0))
    col2.metric("Total Directories", structure.get("total_directories", 0))

    if structure.get("truncated"):
        st.warning("GitHub returned a truncated repository tree. The displayed structure may be incomplete.")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("#### Top-Level Items")
        items = structure.get("top_level_items", [])
        if items:
            pills = "".join(
                f'<span class="tree-pill">{"📂" if item.get("type") == "directory" else "📄"} {html.escape(str(item.get("name", "Unknown")))}</span>'
                for item in items
            )
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.info("No top-level items found.")

    with right:
        st.markdown("#### Important Files")
        important_files = structure.get("important_files", [])
        if important_files:
            pills = "".join(f'<span class="tree-pill">📄 {html.escape(str(f))}</span>' for f in important_files)
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.info("No important files detected.")

    st.markdown("#### File Extensions")
    extensions = structure.get("file_extensions", {})
    if extensions:
        extension_data = [
            {"Extension": ext, "Count": count}
            for ext, count in sorted(extensions.items(), key=lambda item: item[1], reverse=True)
        ]
        st.dataframe(extension_data, use_container_width=True, hide_index=True)
    else:
        st.info("No file extensions detected.")


def display_dependencies(dependencies):
    languages = dependencies.get("languages", {})
    col_a, col_b = st.columns(2)
    col_a.metric("Primary Language", dependencies.get("primary_language") or "Unknown")
    col_b.metric("Total Languages", dependencies.get("total_languages", len(languages)))

    if languages:
        language_data = [
            {"Language": lang, "Files": count}
            for lang, count in sorted(languages.items(), key=lambda item: item[1], reverse=True)
        ]
        st.dataframe(language_data, use_container_width=True, hide_index=True)
    else:
        st.info("No programming languages detected.")

    detected = dependencies.get("dependencies", [])
    dependency_files = dependencies.get("dependency_files", [])

    st.metric("Total Dependencies", dependencies.get("total_dependencies", len(detected)))

    d_left, d_right = st.columns(2, gap="large")
    with d_left:
        st.markdown("#### Detected Packages")
        if detected:
            pills = "".join(f'<span class="tree-pill">{html.escape(str(pkg))}</span>' for pkg in detected)
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.info("No dependencies detected.")
    with d_right:
        st.markdown("#### Dependency Manifests")
        if dependency_files:
            pills = "".join(f'<span class="tree-pill">📄 {html.escape(str(fn))}</span>' for fn in dependency_files)
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.info("No dependency files detected.")


def display_code_analysis(code_analysis):
    analysis = code_analysis.get("analysis", "")
    if analysis:
        st.markdown(f'<div class="surface-card">{analysis}</div>', unsafe_allow_html=True)
    else:
        st.info("No AI code analysis was generated.")

    files_analyzed = code_analysis.get("files_analyzed", [])
    col1, col2 = st.columns(2)
    col1.metric("Files Analyzed", code_analysis.get("total_files_analyzed", len(files_analyzed)))
    col2.metric("Characters Analyzed", code_analysis.get("characters_analyzed", 0))

    if files_analyzed:
        st.markdown("#### Files Analyzed")
        pills = "".join(f'<span class="tree-pill">📄 {html.escape(str(f))}</span>' for f in files_analyzed)
        st.markdown(pills, unsafe_allow_html=True)


def display_final_report(report):
    report_json = json.dumps(report, indent=4, ensure_ascii=False)
    st.download_button(
        label="⬇️ Download Analysis Report (.json)",
        data=report_json,
        file_name="repository_analysis_report.json",
        mime="application/json",
        use_container_width=True,
        type="primary",
        key="download_analysis_report",
    )
    st.json(report, expanded=False)


# ==========================================================
# 5. MAIN APPLICATION
# ==========================================================

def main():
    report = st.session_state.get("repo_report")
    repo_name = (report or {}).get("repository", {}).get("full_name", "IDLE")

    with st.sidebar:
        st.markdown("### 🔍 Analyzer Settings")
        st.caption("LangGraph · Ollama · GitHub API")
        st.divider()

        st.markdown("**Sample Repositories**")
        for idx, sample_url in enumerate(
            [
                "https://github.com/RajCodes1996/Agentic_AI",
                "https://github.com/RajCodes1996/Course_2026",
            ]
        ):
            if st.button(sample_url.split("/")[-1], key=f"repo_sample_{idx}", use_container_width=True):
                st.session_state["repository_url_input"] = sample_url
                st.rerun()

        st.divider()
        st.caption("Developed by **Rajarshi Yadav**")

    st.markdown(
        f"""
        <div class="topbar">
          <div>
            <h1 class="topbar-title">GitHub Repository Analyzer</h1>
            <p class="topbar-sub">Audit repo trees, languages, manifests, and source code with an animated graph.</p>
          </div>
          <div class="chip-row">
            <span class="chip">MINT · CYBER DECK</span>
            <span class="chip chip-cyan">{'REPORT READY' if report else 'STANDBY'}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    graph_slot = st.empty()
    with graph_slot.container():
        render_repo_graph_svg(active_idx=-1, all_done=bool(report), repo_name=repo_name)

    default_url = st.session_state.get("repository_url_input", "")
    in_col, btn_col = st.columns([4.0, 1.1], vertical_alignment="bottom")
    with in_col:
        repository_url = st.text_input(
            "Public GitHub Repository URL",
            value=default_url,
            placeholder="https://github.com/RajCodes1996/Project-Hub-Lite",
            key="repository_url_input",
        )
    with btn_col:
        analyze_button = st.button("🚀 Analyze Repo", type="primary", use_container_width=True)

    if analyze_button:
        if not repository_url.strip():
            st.warning("Please enter a GitHub repository URL.")
        else:
            t0 = time.perf_counter()
            trace_slot = st.empty()
            try:
                target_label = repository_url.strip().split("github.com/")[-1]
                for idx, msg in [
                    (0, "01/05 Fetching repository metadata..."),
                    (1, "02/05 Walking file & directory tree..."),
                ]:
                    with graph_slot.container():
                        render_repo_graph_svg(active_idx=idx, repo_name=target_label)
                    trace_slot.caption(msg)
                    time.sleep(0.18)

                with graph_slot.container():
                    render_repo_graph_svg(active_idx=2, repo_name=target_label)
                trace_slot.caption("03/05 Detecting languages, manifests, and running Ollama code audit...")

                workflow = get_workflow()
                workflow_result = workflow.run(repository_url.strip())
                built_report = workflow_result.get("final_report")

                if not built_report:
                    raise RuntimeError("Workflow did not generate a final report.")
                if not built_report.get("repository") or not built_report.get("structure"):
                    raise RuntimeError("Repository analysis returned incomplete results.")

                for idx, msg in [
                    (3, "04/05 Consolidating code insights..."),
                    (4, "05/05 Packaging final JSON report..."),
                ]:
                    with graph_slot.container():
                        render_repo_graph_svg(active_idx=idx, repo_name=target_label)
                    trace_slot.caption(msg)
                    time.sleep(0.18)

                elapsed = time.perf_counter() - t0
                st.session_state["repo_report"] = built_report
                report = built_report
                done_name = report.get("repository", {}).get("full_name", target_label)

                with graph_slot.container():
                    render_repo_graph_svg(active_idx=-1, all_done=True, repo_name=done_name)
                trace_slot.success(f"Repository analysis completed in {elapsed:.1f}s.")

            except Exception as error:
                with graph_slot.container():
                    render_repo_graph_svg(active_idx=-1, all_done=False, repo_name="ERROR")
                st.error(f"Repository analysis failed: {error}")

    if report:
        st.divider()
        display_metrics(report)
        st.divider()
        display_repository_info(report.get("repository", {}))
        st.divider()

        tab1, tab2, tab3, tab4 = st.tabs(
            [
                "📁 Structure",
                "💻 Languages & Dependencies",
                "🤖 AI Code Analysis",
                "📊 Final Report",
            ]
        )

        with tab1:
            display_structure(report.get("structure", {}))
        with tab2:
            display_dependencies(report.get("dependencies", {}))
        with tab3:
            display_code_analysis(report.get("code_analysis", {}))
        with tab4:
            display_final_report(report)
    else:
        st.info("Enter a public GitHub repository URL above and click **Analyze Repo** to run the graph.")

    st.divider()
    st.markdown(
        '<div class="footer-credit"><strong>GitHub Repository Analyzer</strong> · Developed by <strong>Rajarshi Yadav</strong></div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()