import os
import ollama
import httpx

MODEL_NAME = "qwen2.5:3b"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

client = ollama.Client(host=OLLAMA_HOST)

def generate_response(prompt: str) -> str:
    """
    Generate a response using a local Ollama model.
    """
    try:
        response = client.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except httpx.HTTPError as e:
        raise RuntimeError(
            f"Could not connect to Ollama: {e}"
        ) from e

    except ollama.RequestError as e:
        raise RuntimeError(
            f"Could not connect to Ollama: {e}"
        ) from e
        

    except ollama.ResponseError as e:
        raise RuntimeError(
            f"Ollama model error: {e}"
        ) from e


def generate_conversation_title(query: str) -> str:
    """
    Generate a short conversation title using a local Ollama model.
    """
    prompt = f"""
    Generate a short, descriptive title for a conversation
    based on the user's first message.

    Rules:
    - Maximum 7 words.
    - Use the same language as the user's message.
    - Return only the title.
    - Do not use quotation marks.
    - Do not explain your choice.

    User message: {query}
    """

    try:
        title = generate_response(prompt)

        # Remove unnecessary whitespace and quotation marks
        title = title.strip().strip('"').strip("'")
        title = " ".join(title.split())

        if not title:
            return query[:50]

        return title[:80]

    except RuntimeError:
        # Fallback if Ollama is unavailable
        return query[:50]
