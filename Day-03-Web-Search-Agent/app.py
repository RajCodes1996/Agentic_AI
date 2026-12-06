import re
import time
from html import escape
from urllib.parse import urlsplit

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
    page_title="Nexus Web Research Agent",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# STYLING (uses Streamlit theme variables: light/dark safe)
# --------------------------------------------------

st.markdown(
    """
    <style>
    :root {
        --accent: #F7B72E;
        --accent-text: #FBD38D;
        --accent-soft: rgba(247,183,46,.15);
        --line: rgba(255,255,255,.11);
        --muted: rgba(229,231,235,.66);
    }

    #MainMenu, footer, .stDeployButton {visibility: hidden;}
    .block-container {padding-top: 2rem; max-width: 1180px;}

    div[data-testid="stMarkdownContainer"] h1 {font-size: 1.45rem;}
    div[data-testid="stMarkdownContainer"] h2 {font-size: 1.25rem;}
    div[data-testid="stMarkdownContainer"] h3 {font-size: 1.08rem;}

    .stButton button[kind="primary"] {
        background: var(--accent); border-color: var(--accent);
        color: #1B1405; font-weight: 700;
    }
    .stButton button[kind="primary"] p {color: #1B1405 !important;}
    .stButton button[kind="primary"]:hover {
        background: #E5A21A; border-color: #E5A21A;
    }
    .stButton button[kind="secondary"] {
        border-color: var(--line); background: rgba(255,255,255,.03);
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important; border-radius: 14px;
    }
    div[data-testid="stMetric"] {
        padding: .8rem 1rem; border-radius: 12px;
        border: 1px solid var(--line);
        background: var(--secondary-background-color);
    }
    .stTabs [data-baseweb="tab"] {font-weight: 600;}

    .hero {
        padding: 1.6rem 1.8rem; border-radius: 18px; margin-bottom: 1.2rem;
        border: 1px solid var(--line);
        background: linear-gradient(135deg, rgba(247,183,46,.20),
                    rgba(247,183,46,.06) 55%, rgba(247,183,46,.02));
    }
    .hero-title {font-size: 1.95rem; font-weight: 700; letter-spacing: -.01em;}
    .hero-sub {margin-top: .3rem; color: var(--muted); font-size: .98rem;}
    .pills {margin-top: .85rem;}
    .pill {
        display: inline-block; margin: 0 .4rem .3rem 0; padding: .15rem .75rem;
        border-radius: 999px; font-size: .78rem; font-weight: 600;
        border: 1px solid rgba(251,211,141,.35); color: var(--accent-text);
        background: var(--accent-soft);
    }

    .stepper {display: flex; gap: .6rem; margin: .6rem 0 1rem;}
    .step {
        flex: 1; padding: .75rem .95rem; border-radius: 12px;
        border: 1px solid var(--line);
        background: var(--secondary-background-color);
    }
    .step .t {font-weight: 600; font-size: .9rem;}
    .step .s {font-size: .78rem; color: var(--muted); margin-top: .15rem;}
    .step .n {
        display: inline-block; width: 1.4rem; height: 1.4rem; line-height: 1.4rem;
        text-align: center; border-radius: 50%; margin-right: .5rem;
        font-size: .75rem; background: rgba(255,255,255,.12);
    }
    .step.active {border-color: var(--accent); box-shadow: 0 0 0 2px rgba(247,183,46,.28);}
    .step.active .n {background: var(--accent); color: #1B1405; animation: pulse 1.2s infinite;}
    .step.done {border-color: rgba(52,211,153,.6);}
    .step.done .n {background: #10B981; color: #fff;}
    .step.error {border-color: rgba(248,113,113,.7);}
    .step.error .n {background: #EF4444; color: #fff;}
    @keyframes pulse {50% {opacity: .45;}}

    .badge {
        display: inline-block; margin-right: .35rem; padding: .08rem .6rem;
        border-radius: 999px; font-size: .72rem; font-weight: 600;
    }
    .badge.ok {color: #34D399; background: rgba(52,211,153,.14);}
    .badge.warn {color: #FBBF24; background: rgba(251,191,36,.14);}
    .badge.bad {color: #F87171; background: rgba(248,113,113,.14);}
    .badge.info {color: var(--accent-text); background: var(--accent-soft);}

    .cite {
        display: inline-block; padding: 0 .45rem; border-radius: 6px;
        font-size: .72rem; font-weight: 600; color: var(--accent-text);
        background: var(--accent-soft);
    }
    .src-title {font-weight: 600; font-size: 1rem;}
    .src-meta {color: var(--muted); font-size: .83rem; margin-top: .15rem;}

    .credit {
        text-align: center; color: var(--muted); font-size: .82rem;
        margin: 2.2rem 0 .5rem; padding-top: 1rem;
        border-top: 1px solid var(--line);
    }
    .credit b {color: var(--accent-text);}

    .feature {
        padding: 1.05rem 1.15rem; border-radius: 14px; height: 100%;
        border: 1px solid var(--line);
        background: var(--secondary-background-color);
    }
    .feature b {display: block; margin-bottom: .25rem;}
    .feature span {color: var(--muted); font-size: .88rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# CONSTANTS
# --------------------------------------------------

EXAMPLES = [
    "Latest trends in generative AI",
    "Best machine learning research topics for M.Tech students",
    "How does retrieval-augmented generation work?",
]

STEPS = [
    ("search", "Search & extract", "Find and read pages"),
    ("analyze", "AI analysis", "Draft the report"),
    ("validate", "Citation check", "Verify references"),
    ("done", "Report ready", "Review results"),
]

STAGE_LABELS = {
    "search": "Search & extraction",
    "analyze": "AI analysis",
    "validate": "Citation validation",
}

ACTIVE_TEXT = {
    "search": "Fetching pages...",
    "analyze": "Model reading sources...",
    "validate": "Checking citations...",
}

# --------------------------------------------------
# HELPERS
# --------------------------------------------------


def stepper_html(states, details):
    parts = []

    for index, (key, title, subtitle) in enumerate(STEPS, start=1):
        state = states.get(key, "pending")
        icon = {
            "pending": str(index),
            "active": "●",
            "done": "✓",
            "error": "✕",
        }[state]
        detail = details.get(key) or subtitle

        parts.append(
            f'<div class="step {state}">'
            f'<div class="t"><span class="n">{icon}</span>{escape(title)}</div>'
            f'<div class="s">{escape(detail)}</div></div>'
        )

    return '<div class="stepper">' + "".join(parts) + "</div>"


class ProgressTracker:
    """Draws the live stage tracker and records stage durations."""

    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.start = time.time()
        self.current = None
        self.stage_start = self.start
        self.states = {}
        self.details = {}
        self.durations = []
        self._render()

    def _render(self):
        self.placeholder.markdown(
            stepper_html(self.states, self.details),
            unsafe_allow_html=True,
        )

    def _close(self, now):
        if self.current in STAGE_LABELS:
            seconds = now - self.stage_start
            self.states[self.current] = "done"
            self.details[self.current] = f"{seconds:.1f}s"
            self.durations.append((STAGE_LABELS[self.current], seconds))

    def __call__(self, stage, message=""):
        now = time.time()

        if stage != self.current:
            self._close(now)

        if stage == "done":
            self.current = "done"
            self.states["done"] = "done"
            self.details["done"] = f"{now - self.start:.1f}s total"
        elif stage != self.current:
            self.current = stage
            self.stage_start = now
            self.states[stage] = "active"
            self.details[stage] = ACTIVE_TEXT.get(stage, "Working...")

        self._render()

    def writing(self):
        self.details["analyze"] = "Writing report..."
        self._render()

    def fail(self):
        if self.current:
            self.states[self.current] = "error"
            self.details[self.current] = "Failed"
            self._render()

    def total(self):
        return time.time() - self.start


def clean_report(text):
    """Fix headings small models write as one giant '# ...' line."""

    cleaned = []

    for line in text.splitlines():
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)

        if heading and len(heading.group(2)) > 70:
            head, sep, rest = heading.group(2).partition(": ")

            if sep and len(head) <= 40:
                cleaned.extend([f"### {head}", "", rest])
            else:
                cleaned.append(heading.group(2))
            continue

        section = re.match(
            r"^(Executive Summary|Key Findings|Detailed Analysis):\s+(.+)$",
            line,
            flags=re.IGNORECASE,
        )

        if section:
            cleaned.extend([f"### {section.group(1)}", "", section.group(2)])
            continue

        cleaned.append(line)

    return "\n".join(cleaned)


def display_report(body):
    """Escape HTML from the model/web, then style citation markers."""

    safe = escape(clean_report(body), quote=False)

    return re.sub(
        r"\[Source\s+(\d+)\]",
        r'<span class="cite">Source \1</span>',
        safe,
        flags=re.IGNORECASE,
    )


def domain_of(source):
    name = getattr(source, "source", None)

    if name:
        return name

    return urlsplit(getattr(source, "url", "") or "").hostname or "unknown"


def status_badge(status):
    mapping = {
        "success": ("ok", "Full page"),
        "fallback_snippet": ("warn", "Snippet only"),
        "failed": ("bad", "Extraction failed"),
    }
    kind, label = mapping.get(status, ("info", str(status)))

    return f'<span class="badge {kind}">{escape(label)}</span>'


def model_label(provider):
    ollama = settings.OLLAMA_MODEL
    gemini = settings.GEMINI_MODEL

    if provider == "ollama":
        return f"Ollama · {ollama}"

    if provider == "gemini":
        return f"Gemini · {gemini}"

    return f"Ollama · {ollama} (fallback: Gemini · {gemini})"


def set_query(value):
    st.session_state["query"] = value


def show_causes(error):
    cause = error.__cause__

    while cause is not None:
        st.caption(f"Cause: {cause}")
        cause = cause.__cause__


def render_result(result, meta):
    """Draw a finished result from session state."""

    body = result.report.split("## Citation Validation")[0].strip()
    validation = result.citation_validation
    cited = set(getattr(validation, "valid_source_numbers", ()) or ())
    citation_count = len(
        re.findall(r"\[Source\s+\d+\]", body, flags=re.IGNORECASE)
    )
    excluded = getattr(result, "rejected_sources", []) or []

    metric_cols = st.columns(4)
    metric_cols[0].metric("Sources used", len(result.research_results))
    metric_cols[1].metric("Pages excluded", len(excluded))
    metric_cols[2].metric("Citations", citation_count)
    metric_cols[3].metric("Total time", f"{meta['total']:.0f}s")

    tab_report, tab_sources, tab_quality, tab_run = st.tabs(
        ["📄 Report", "🌐 Sources", "🛡️ Quality checks", "⏱️ Run details"]
    )

    # ---------------- REPORT ----------------
    with tab_report:
        if validation is None or not validation.is_valid:
            st.warning(
                "**Unverified report.** The model did not produce valid "
                "source citations, so claims may not come from the "
                "sources. Check the Sources tab before relying on it."
            )

        with st.container(border=True):
            st.markdown(display_report(body), unsafe_allow_html=True)

        slug = re.sub(r"[^a-z0-9]+", "_", result.query.lower()).strip("_")
        st.download_button(
            "⬇️ Download report (Markdown)",
            data=result.report,
            file_name=f"research_{slug[:40] or 'report'}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    # ---------------- SOURCES ----------------
    with tab_sources:
        for index, source in enumerate(result.research_results, start=1):
            with st.container(border=True):
                left, right = st.columns([5, 1])

                badges = status_badge(source.extraction_status)

                if validation is not None:
                    if index in cited:
                        badges += '<span class="badge ok">Cited in report</span>'
                    else:
                        badges += '<span class="badge warn">Not cited</span>'

                score = (
                    f"{source.score:.2f}"
                    if isinstance(source.score, float)
                    else "n/a"
                )

                left.markdown(
                    f'<div class="src-title">Source {index}: '
                    f"{escape(source.title)}</div>"
                    f'<div class="src-meta">{escape(domain_of(source))} · '
                    f"relevance {score}</div>"
                    f'<div style="margin-top:.4rem">{badges}</div>',
                    unsafe_allow_html=True,
                )

                right.link_button(
                    "Open ↗", source.url, use_container_width=True
                )

                if source.extraction_error:
                    st.caption(f"Note: {source.extraction_error}")

                label = (
                    "Preview extracted text"
                    if source.extraction_status == "success"
                    else "Preview search snippet (page could not be read)"
                )

                with st.expander(label):
                    preview = source.content.strip()

                    if len(preview) > 1500:
                        preview = preview[:1500].rstrip() + " ..."

                    st.text(preview)

        if excluded:
            st.markdown("**Excluded as low quality**")

            for source, reason in excluded:
                st.markdown(f"- {source.title} — *{reason}*")

    # ---------------- QUALITY ----------------
    with tab_quality:
        has_citations = bool(getattr(validation, "has_citations", False))
        invalid = getattr(validation, "invalid_source_numbers", ()) or ()
        malformed = getattr(validation, "malformed_citations", ()) or ()

        checks = [
            (has_citations, "Report contains source citations"),
            (not invalid, "All cited source numbers exist"),
            (not malformed, "Citations use the [Source N] format"),
            (not excluded, "No low-quality pages were needed"),
        ]

        for passed, label in checks:
            st.markdown(f"{'✅' if passed else '⚠️'} {label}")

        if invalid:
            st.caption(f"Unavailable sources referenced: {list(invalid)}")

        if malformed:
            st.caption(f"Incorrectly formatted citations: {list(malformed)}")

        st.info(
            "These checks confirm that citations exist and point to real "
            "sources. They do not prove a source supports its claim."
        )

    # ---------------- RUN DETAILS ----------------
    with tab_run:
        st.table(
            [
                {"Stage": label, "Time (s)": round(seconds, 1)}
                for label, seconds in meta["durations"]
            ]
        )
        st.markdown(
            f"**Question:** {meta['query']}  \n"
            f"**Model:** {meta['model']}  \n"
            f"**Pages requested:** {meta['max_results']}"
        )

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("### ⚙️ Settings")

    provider = st.selectbox(
        "LLM provider",
        options=["ollama", "hybrid", "gemini"],
        index=0,
        format_func=lambda value: {
            "ollama": "Ollama (local)",
            "hybrid": "Hybrid (local + Gemini fallback)",
            "gemini": "Gemini (cloud)",
        }[value],
        help="Ollama runs on your machine. Gemini is faster but needs an API key.",
    )

    max_results = st.slider(
        "Pages to analyze",
        min_value=1,
        max_value=20,
        value=3,
        help="Fewer pages make local models much faster. More pages give broader evidence.",
    )

    st.caption(f"Model: {model_label(provider)}")
    st.caption(f"Search: {settings.SEARCH_PROVIDER}")

    st.divider()

    st.caption("Developed by **@Rajarshi-Yadav**")

    with st.expander("How it works"):
        st.markdown(
            "1. **Search** the web for your question\n"
            "2. **Extract** readable text from each page\n"
            "3. **Filter** blocked or low-quality pages\n"
            "4. **Write** a report from the sources only\n"
            "5. **Validate** that citations point to real sources"
        )

# --------------------------------------------------
# HERO + INPUT
# --------------------------------------------------

st.markdown(
    '<div class="hero">'
    '<div class="hero-title">🔎 Nexus Web Research Agent</div>'
    '<div class="hero-sub">Evidence-based research reports with source'
    "citations, built from live web pages developed by <b>Rajarshi-Yadav</b>.</div>"
    '<div class="pills"><span class="pill">Live web search</span>'
    '<span class="pill">Source filtering</span>'
    '<span class="pill">Citation validation</span>'
    '<span class="pill">Runs locally</span></div></div>',
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.markdown("**Research question**")

    query = st.text_area(
        "Research question",
        key="query",
        height=90,
        placeholder="e.g. What are the current approaches to reducing LLM hallucination?",
        label_visibility="collapsed",
    )

    st.caption("Try an example")

    example_cols = st.columns(len(EXAMPLES))

    for index, (column, example) in enumerate(zip(example_cols, EXAMPLES)):
        column.button(
            example,
            key=f"example_{index}",
            on_click=set_query,
            args=(example,),
            use_container_width=True,
        )

    start_research = st.button(
        "🚀 Start research",
        type="primary",
        use_container_width=True,
    )

# --------------------------------------------------
# RESEARCH EXECUTION
# --------------------------------------------------

if start_research:

    if not query.strip():
        st.warning("Please enter a research question.")

    else:
        settings.LLM_PROVIDER = provider

        st.session_state.pop("result", None)
        st.session_state.pop("meta", None)

        agent = ResearchAgent()

        tracker = ProgressTracker(st.empty())
        report_box = st.empty()
        buffer = []

        def on_token(piece):
            """Show the report live as the model writes it."""

            if not buffer:
                tracker.writing()

            buffer.append(piece)
            report_box.markdown("".join(buffer) + " ▌")

        succeeded = False

        try:
            result = agent.research(
                query=query.strip(),
                max_results=max_results,
                on_progress=tracker,
                on_token=on_token,
            )

            st.session_state["result"] = result
            st.session_state["meta"] = {
                "total": tracker.total(),
                "durations": tracker.durations,
                "query": query.strip(),
                "model": model_label(provider),
                "max_results": max_results,
            }
            succeeded = True

        except ResearchAgentError as error:
            tracker.fail()
            report_box.empty()
            st.error(f"Research failed: {error}")
            show_causes(error)

        except Exception as error:
            tracker.fail()
            report_box.empty()
            st.error("An unexpected application error occurred.")
            st.exception(error)

        # Rerun so the saved result is drawn cleanly and survives
        # reruns caused by buttons such as Download.
        if succeeded:
            st.rerun()

# --------------------------------------------------
# RESULT / EMPTY STATE
# --------------------------------------------------

if "result" in st.session_state and not start_research:
    render_result(st.session_state["result"], st.session_state["meta"])

elif not start_research:
    feature_cols = st.columns(3)
    features = [
        ("Grounded in sources", "Reports use only the pages found for your question."),
        ("Verifiable citations", "Each claim is tagged [Source N] and checked against real sources."),
        ("Quality filtering", "Blocked, empty and low-quality pages are excluded automatically."),
    ]

    for column, (title, text) in zip(feature_cols, features):
        column.markdown(
            f'<div class="feature"><b>{title}</b><span>{text}</span></div>',
            unsafe_allow_html=True,
        )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
    '<div class="credit">Developed by <b>@Rajarshi-Yadav</b></div>',
    unsafe_allow_html=True,
)