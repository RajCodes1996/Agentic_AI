import json
import re

import pandas as pd

from src.graph.state import OrchestratorState

MAX_GROUPS = 50          # columns with more unique values are not grouped
SUMMARY_TOKENS = 160     # output budget of the single LLM call
# Columns that must not be summed.
NOT_ADDITIVE = re.compile(r"(^|_| )(id|year|month|day|age|zip|code|rating|score|rate|price|percent)($|_| )", re.I)


def _add_error(state, message):
    """Return an error update without discarding previous errors."""
    return {
        "errors": list(state.get("errors", [])) + [str(message)]
    }


def planner_node(state: OrchestratorState, llm=None):
    """Create the execution plan (rule-based, no LLM call)."""
    return {"plan": {
        "objective": state.get("goal", ""),
        "steps": [
            "Profile the dataset and check data quality",
            "Compare totals and averages across categories",
            "Derive findings and recommendations",
            "Write and verify the business report",
        ],
    }}


def data_analyst_node(state: OrchestratorState):
    """Calculate factual dataset statistics using Pandas."""
    try:
        dataframe = state.get("dataframe")

        if not isinstance(dataframe, pd.DataFrame):
            raise ValueError("A valid Pandas DataFrame is required.")

        if dataframe.empty:
            raise ValueError("The uploaded dataset is empty.")

        numeric_columns = dataframe.select_dtypes(
            include="number"
        )

        categorical_columns = dataframe.select_dtypes(
            exclude=["number", "datetime", "timedelta"]
        )

        numeric_summary = (
            numeric_columns.describe()
            .round(2)
            .to_dict()
        )

        categorical_summary = {}

        for column in categorical_columns.columns:
            categorical_summary[column] = {
                "unique_values": int(
                    dataframe[column].nunique(dropna=True)
                ),
                "top_values": (
                    dataframe[column]
                    .value_counts(dropna=True)
                    .head(5)
                    .to_dict()
                ),
            }

        # Calculate numeric totals and averages for each category.
        grouped_numeric_summary = {}

        # Skip ID/date/free-text columns: grouping them is slow and meaningless.
        group_columns = [
            column for column, info in categorical_summary.items()
            if info["unique_values"] <= MAX_GROUPS
        ]

        for category_column in group_columns:
            grouped_numeric_summary[category_column] = {}

            for numeric_column in numeric_columns.columns:
                grouped = (
                    dataframe.groupby(
                        category_column,
                        dropna=False,
                    )[numeric_column]
                    .agg(["sum", "mean", "count"])
                    .round(2)
                )

                grouped_numeric_summary[category_column][
                    numeric_column
                ] = {
                    str(group_name): {
                        "sum": float(values["sum"]),
                        "mean": float(values["mean"]),
                        "count": int(values["count"]),
                    }
                    for group_name, values in grouped.iterrows()
                }

        summary = {
            "rows": int(dataframe.shape[0]),
            "columns_count": int(dataframe.shape[1]),
            "columns": list(dataframe.columns),
            "data_types": {
                column: str(dtype)
                for column, dtype in dataframe.dtypes.items()
            },
            "missing_values": {
                column: int(count)
                for column, count in (
                    dataframe.isnull().sum().items()
                )
            },
            "duplicate_rows": int(
                dataframe.duplicated().sum()
            ),
            "numeric_summary": numeric_summary,
            "categorical_summary": categorical_summary,
            "grouped_numeric_summary": grouped_numeric_summary,
            "sample_rows": dataframe.head(5).to_dict(
                orient="records"
            ),
        }

        # Convert NumPy/Pandas values into JSON-safe values.
        summary = json.loads(
            json.dumps(summary, default=str)
        )

        return {"dataset_summary": summary}

    except Exception as exc:
        return _add_error(state, f"Data Analyst Agent failed: {exc}")


def _fmt(value):
    return f"{value:,.0f}" if float(value).is_integer() else f"{value:,.2f}"


def insight_node(state: OrchestratorState, llm=None):
    """Compute findings directly from the statistics (exact, no LLM call)."""
    if state.get("errors"):
        return {}

    try:
        summary = state["dataset_summary"]
        findings, actions = [], []

        for category, metrics in summary.get("grouped_numeric_summary", {}).items():
            for metric, groups in list(metrics.items())[:3]:
                if len(groups) < 2:
                    continue

                key = "mean" if NOT_ADDITIVE.search(metric) else "sum"
                label = "average" if key == "mean" else "total"
                ranked = sorted(groups.items(), key=lambda g: g[1][key], reverse=True)
                (top, top_v), (low, low_v) = ranked[0], ranked[-1]
                text = (
                    f"By {category}, {top} has the highest {label} {metric} "
                    f"({_fmt(top_v[key])}) and {low} the lowest ({_fmt(low_v[key])})."
                )
                total = sum(v[key] for _, v in ranked)
                if key == "sum" and total > 0 and all(v[key] >= 0 for _, v in ranked):
                    text += f" {top} contributes {top_v[key] / total:.0%}."

                findings.append(text)
                actions.append(
                    f"Investigate why {low} trails {top} on {metric} by {category}."
                )

        if not findings:
            for metric, stats in list(summary.get("numeric_summary", {}).items())[:3]:
                findings.append(
                    f"{metric} averages {_fmt(stats['mean'])} "
                    f"(range {_fmt(stats['min'])} to {_fmt(stats['max'])})."
                )

        if not findings:
            findings.append("No numeric patterns could be computed from this dataset.")

        missing = sum(summary.get("missing_values", {}).values())
        if missing:
            actions.insert(0, f"Fix the {missing} missing values before making decisions.")
        if summary.get("duplicate_rows"):
            actions.insert(0, f"Review the {summary['duplicate_rows']} duplicate rows.")
        if not actions:
            actions.append("Collect more categories or time data for deeper comparison.")

        return {"insights": {
            "key_findings": findings[:6],
            "recommendations": actions[:5],
        }}

    except Exception as exc:
        return _add_error(state, f"Insight Agent failed: {exc}")


def writer_node(state: OrchestratorState, llm):
    """Write the report. The only LLM call: a short executive summary."""
    if state.get("errors"):
        return {}

    try:
        summary = state.get("dataset_summary", {})
        insights = state.get("insights", {})
        findings = insights.get("key_findings", [])
        facts = "\n".join(f"- {f}" for f in findings[:4])
        kwargs = {}
        if state.get("on_token"):
            kwargs["on_token"] = state["on_token"]

        text = llm.generate(
            prompt=(
                f"Objective: {state.get('goal', '')}\n"
                f"Facts:\n{facts}\n\n"
                "Write an executive summary in 3 short sentences using only these facts."
            ),
            system_prompt="You are a concise business analyst.",
            temperature=0.1,
            max_tokens=SUMMARY_TOKENS,
            **kwargs,
        ).strip()

        if not text:
            raise ValueError("Writer returned an empty report.")

        def bullets(items):
            return "\n".join(f"- {item}" for item in items)

        columns = ", ".join(map(str, summary.get("columns", [])))
        body = (
            f"## Dataset\n\n{summary.get('rows', 0)} rows, "
            f"{summary.get('columns_count', 0)} columns: {columns}\n\n"
            f"## Key Findings\n\n{bullets(findings)}\n\n"
            f"## Recommendations\n\n{bullets(insights.get('recommendations', []))}\n\n"
            "## Limitations\n\nDescriptive statistics only; "
            "they show differences, not their causes."
        )

        return {
            "executive_summary": text,
            "report_body": body,
            "report": f"## Executive Summary\n\n{text}\n\n{body}",
        }

    except Exception as exc:
        return _add_error(state, f"Writer Agent failed: {exc}")


def _numbers(text):
    return {float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def reviewer_node(state: OrchestratorState, llm=None):
    """Verify every number in the LLM summary against the facts (no LLM call)."""
    if state.get("errors"):
        return {}

    summary_text = state.get("executive_summary", "")
    findings = state.get("insights", {}).get("key_findings", [])
    allowed = _numbers(
        " ".join([state.get("goal", ""), state.get("report_body", "")] + findings)
    )
    unsupported = _numbers(summary_text) - allowed
    update = {
        "review_approved": True,
        "review_attempts": state.get("review_attempts", 0) + 1,
        "review_feedback": "All numbers in the summary match the computed statistics.",
    }

    if unsupported:
        fallback = " ".join(findings[:3])
        update["report"] = (
            f"## Executive Summary\n\n{fallback}\n\n{state.get('report_body', '')}"
        )
        update["review_feedback"] = (
            "The AI summary contained unverified numbers, "
            "so it was replaced with computed findings."
        )

    return update


def aggregator_node(state: OrchestratorState):
    """Prepare the final result for the user."""
    report = state.get("report", "")
    feedback = state.get("review_feedback", "")

    if state.get("review_approved", False):
        status = "APPROVED"
    else:
        status = "REVIEW NOT APPROVED"

    final_output = f"""# Multi-Agent Business Analysis

**Review Status:** {status}

{report}

---

## Reviewer Feedback

{feedback or "No reviewer feedback available."}
"""

    return {"final_output": final_output}