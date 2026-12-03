import json

import ai_assistant


def test_ticket_intelligence_returns_valid_classification(monkeypatch):
    expected = {
        "category": "Network",
        "priority": "High",
        "department": "ICT Department",
        "reason": "The library Wi-Fi is unavailable.",
        "recommended_action": "Refer the network outage to ICT.",
    }
    monkeypatch.setattr(
        ai_assistant,
        "generate_response",
        lambda *args, **kwargs: json.dumps(expected),
    )

    result = ai_assistant.get_ticket_intelligence(
        "The library Wi-Fi is not working."
    )

    assert result == expected


def test_ticket_intelligence_returns_none_for_empty_description():
    assert ai_assistant.get_ticket_intelligence("   ") is None


def test_ticket_intelligence_returns_none_when_provider_fails(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(ai_assistant, "generate_response", fail)

    assert ai_assistant.get_ticket_intelligence(
        "The library Wi-Fi is not working."
    ) is None


def test_ticket_intelligence_handles_invalid_json(monkeypatch):
    monkeypatch.setattr(
        ai_assistant,
        "generate_response",
        lambda *args, **kwargs: "not valid JSON",
    )

    assert ai_assistant.get_ticket_intelligence(
        "The library Wi-Fi is not working."
    ) is None


def test_ticket_intelligence_applies_safe_category_and_priority_defaults(monkeypatch):
    response = {
        "category": "Unrecognised category",
        "priority": "Urgent-ish",
        "department": "ICT",
        "reason": "Reason supplied.",
        "recommended_action": "Action supplied.",
    }
    monkeypatch.setattr(
        ai_assistant,
        "generate_response",
        lambda *args, **kwargs: json.dumps(response),
    )

    result = ai_assistant.get_ticket_intelligence(
        "The library Wi-Fi is not working."
    )

    assert result["category"] == "Other"
    assert result["priority"] == "Medium"
    assert result["department"] == "ICT"
