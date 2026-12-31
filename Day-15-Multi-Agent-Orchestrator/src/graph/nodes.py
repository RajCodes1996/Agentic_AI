import json
import re

import pandas as pd

from src.graph.state import OrchestratorState
from src.models.agent_models import (
    AgentPlan,
    InsightResult,
    ReviewResult,
)


def _generate(llm, prompt, system_prompt, max_tokens=1024):
    """Generate a response with a controlled output budget."""
    return llm.generate(
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=0.2,
        max_tokens=max_tokens,
    )


def _parse_json(text):
    """Extract a JSON object from an LLM response."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)

        if not match:
            raise ValueError("LLM response did not contain valid JSON.")

        return json.loads(match.group(0))


def _parse_model(
    llm,
    prompt,
    system_prompt,
    model,
    max_tokens=512,
):
    """Generate and validate a structured Pydantic response."""
    response = _generate(
        llm,
        prompt,
        system_prompt,
        max_tokens=max_tokens,
    )
    data = _parse_json(response)
    return model.model_validate(data)


def _add_error(state, message):
    """Return an error update without discarding previous errors."""
    return {
        "errors": list(state.get("errors", [])) + [str(message)]
    }


def planner_node(state: OrchestratorState, llm):
    """Create a structured execution plan."""
    try:
        prompt = f"""
User objective:
{state.get("goal", "")}

Dataset summary:
{json.dumps(state.get("dataset_summary", {}), indent=2)}

Create a practical step-by-step plan for analyzing this dataset
and preparing a professional business report.

Return ONLY valid JSON:
{{
    "objective": "clear objective",
    "steps": ["step 1", "step 2", "step 3"]
}}
"""
        plan = _parse_model(
            llm,
            prompt,
            "You are a professional data analysis planning agent.",
            AgentPlan,
        )

        return {"plan": plan.model_dump()}

    except Exception as exc:
        return _add_error(state, f"Planner Agent failed: {exc}")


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
            include=["object", "str", "category", "bool"]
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

        for category_column in categorical_columns.columns:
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


def insight_node(state: OrchestratorState, llm):
    """Interpret verified dataset statistics and create insights."""
    try:
        prompt = f"""
Business objective:
{state.get("goal", "")}

Verified dataset analysis:
{json.dumps(state.get("dataset_summary", {}), indent=2)}

Important instructions:
- Use grouped_numeric_summary to compare products and regions.
- Use SUM to identify the highest total sales or units.
- Clearly distinguish monetary sales values from unit quantities.
- Never describe one transaction as a product's total sales.
- Never invent numerical facts.
- Mention the actual category and its calculated total.
- If the data does not support a conclusion, say so.

Create concise, specific business insights and practical
recommendations based ONLY on the supplied statistics.

Return ONLY valid JSON:
{{
    "key_findings": [
        "finding 1",
        "finding 2"
    ],
    "recommendations": [
        "recommendation 1",
        "recommendation 2"
    ]
}}
"""
        insights = _parse_model(
            llm,
            prompt,
            "You are a careful business intelligence analyst.",
            InsightResult,
        )

        return {"insights": insights.model_dump()}

    except Exception as exc:
        return _add_error(state, f"Insight Agent failed: {exc}")


def writer_node(state: OrchestratorState, llm):
    """Prepare the business report."""
    try:
        prompt = f"""
Prepare a professional business analysis report.

Objective:
{state.get("goal", "")}

Execution plan:
{json.dumps(state.get("plan", {}), indent=2)}

Dataset analysis:
{json.dumps(state.get("dataset_summary", {}), indent=2)}

Business insights:
{json.dumps(state.get("insights", {}), indent=2)}

Previous reviewer feedback:
{state.get("review_feedback", "No previous feedback.")}

Requirements:
- Include an executive summary.
- Explain the dataset and its characteristics.
- Present important findings.
- Include practical recommendations.
- Include limitations where relevant.
- Never invent numerical statistics.
- Use clear professional Markdown formatting.
"""
        report = _generate(
            llm,
            prompt,
            "You are a professional business report writer.",
        )

        if not report.strip():
            raise ValueError("Writer returned an empty report.")

        return {"report": report.strip()}

    except Exception as exc:
        return _add_error(state, f"Writer Agent failed: {exc}")


def reviewer_node(state: OrchestratorState, llm):
    """Evaluate report quality and request approval or revision."""
    try:
        prompt = f"""
Review this business analysis report.

Original objective:
{state.get("goal", "")}

Verified dataset statistics:
{json.dumps(state.get("dataset_summary", {}), indent=2)}

Report:
{state.get("report", "")}

Check:
- Does the report address the objective?
- Are findings supported by the supplied statistics?
- Are recommendations practical?
- Is the report clear and professionally structured?

Return ONLY valid JSON:
{{
    "approved": true,
    "feedback": "brief review feedback",
    "suggestions": []
}}
"""
        review = _parse_model(
            llm,
            prompt,
            "You are a strict but constructive report quality reviewer.",
            ReviewResult,
        )

        return {
            "review_approved": review.approved,
            "review_feedback": review.feedback,
            "review_attempts": (
                state.get("review_attempts", 0) + 1
            ),
        }

    except Exception as exc:
        return _add_error(state, f"Reviewer Agent failed: {exc}")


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