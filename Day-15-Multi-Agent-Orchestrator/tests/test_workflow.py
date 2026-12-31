import threading

import pandas as pd

from src.graph.workflow import build_workflow


class FakeLLM:
    def __init__(self):
        self.calls = 0

    def generate(self, prompt, on_token=None, **kwargs):
        self.calls += 1
        if on_token:
            on_token("Sales vary.")
        return "Sales vary."


def test_complete_workflow_uses_one_llm_call_and_streams():
    llm = FakeLLM()
    seen = []

    result = build_workflow(llm).invoke({
        "goal": "Analyze sales performance.",
        "dataframe": pd.DataFrame({
            "Product": ["A", "B", "A", "C"],
            "Sales": [100, 200, 150, 300],
        }),
        "errors": [],
        "review_attempts": 0,
        # Streamlit can only update from the calling thread.
        "on_token": lambda text: seen.append(threading.current_thread()),
    })

    assert not result.get("errors"), result.get("errors")
    assert llm.calls == 1
    assert seen == [threading.main_thread()]
    assert result["review_approved"] is True
    assert result["final_output"]


def test_errors_skip_llm():
    llm = FakeLLM()
    result = build_workflow(llm).invoke({"goal": "x", "errors": []})

    assert result["errors"]
    assert llm.calls == 0
