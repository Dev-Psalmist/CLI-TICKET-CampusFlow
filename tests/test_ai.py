import ai_assistant


def test_generate_response_uses_selected_provider(monkeypatch):
    monkeypatch.setattr(
        ai_assistant,
        "get_selected_provider",
        lambda: "Groq",
    )
    monkeypatch.setattr(
        ai_assistant,
        "generate_groq_response",
        lambda prompt, model, temperature: "test response",
    )

    result = ai_assistant.generate_response("Summarise this ticket")

    assert result == "test response"


def test_generate_response_rejects_unknown_provider():
    import pytest

    with pytest.raises(ValueError, match="Unsupported AI provider"):
        ai_assistant.generate_response(
            "Test prompt",
            provider="UnknownProvider",
        )
