
import json
import pytest
from unittest.mock import Mock

from src.services.ticket_analyzer import TicketAnalyzer


def test_analyze_negative_critical_ticket():
    llm = Mock()
    llm.generate.return_value = json.dumps({
        "sentiment": "negative",
        "priority": "critical"
    })

    analyzer = TicketAnalyzer(llm)

    result = analyzer.analyze(
        "System outage",
        "Our entire system is down."
    )

    assert result == {
        "sentiment": "negative",
        "priority": "critical"
    }


def test_analyze_positive_low_priority_ticket():
    llm = Mock()
    llm.generate.return_value = json.dumps({
        "sentiment": "positive",
        "priority": "low"
    })

    analyzer = TicketAnalyzer(llm)

    result = analyzer.analyze(
        "Thank you",
        "Your support was excellent."
    )

    assert result["sentiment"] == "positive"
    assert result["priority"] == "low"


def test_invalid_values_use_defaults():
    llm = Mock()
    llm.generate.return_value = json.dumps({
        "sentiment": "angry",
        "priority": "urgent"
    })

    result = TicketAnalyzer(llm).analyze(
        "Help",
        "I need assistance."
    )

    assert result == {
        "sentiment": "neutral",
        "priority": "medium"
    }


def test_invalid_json_uses_defaults():
    llm = Mock()
    llm.generate.return_value = "Not valid JSON"

    result = TicketAnalyzer(llm).analyze(
        "Help",
        "Something is wrong."
    )

    assert result["sentiment"] == "neutral"
    assert result["priority"] == "medium"


def test_empty_subject():
    analyzer = TicketAnalyzer(Mock())

    with pytest.raises(ValueError):
        analyzer.analyze("", "Something is wrong.")


def test_empty_description():
    analyzer = TicketAnalyzer(Mock())

    with pytest.raises(ValueError):
        analyzer.analyze("Help", "")
