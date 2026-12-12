import pytest
import ollama

from app import llm


def test_generate_response(monkeypatch):
    def fake_chat(**kwargs):
        return {
            "message": {
                "content": "RAG combines retrieval and generation."
            }
        }

    monkeypatch.setattr(llm.client, "chat", fake_chat)

    result = llm.generate_response("Explain RAG")

    assert result == "RAG combines retrieval and generation."


def test_generate_response_connection_error(monkeypatch):

    def fake_chat(**kwargs):
        raise ollama.RequestError("Connection refused")

    monkeypatch.setattr(llm.client, "chat", fake_chat)

    with pytest.raises(RuntimeError, match="Could not connect to Ollama"):
        llm.generate_response("Explain RAG")


def test_generate_response_model_error(monkeypatch):

    def fake_chat(**kwargs):
        raise ollama.ResponseError("Model not found")

    monkeypatch.setattr(llm.client, "chat", fake_chat)

    with pytest.raises(RuntimeError, match="Ollama model error"):
        llm.generate_response("Explain RAG")