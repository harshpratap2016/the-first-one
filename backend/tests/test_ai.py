import pytest

from backend.app.services.ai_service import AIService


@pytest.mark.asyncio
async def test_extract_text_handles_multiple_response_formats():
    service = AIService()

    assert service._extract_text("plain text") == "plain text"
    assert service._extract_text({"content": "hello"}) == "hello"
    assert service._extract_text({"choices": [{"message": {"content": "choice text"}}]}) == "choice text"
    assert service._extract_text({"message": {"content": "ollama response"}}) == "ollama response"
    assert service._extract_text(None) is None
