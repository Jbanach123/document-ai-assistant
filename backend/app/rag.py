from app.vector_store import search_chunks
from app.llm import generate_response


def generate_rag_response(
    query: str,
    n_results: int = 3,
    document_id: str | None = None,
    history: list[dict] | None = None
) -> dict:
    """
    Retrieve relevant document chunks and generate an answer using an LLM.
    """

    # Retrieve relevant chunks
    results = search_chunks(
        query=query,
        n_results=n_results,
        document_id=document_id
    )


    # Build context from retrieved chunks
    context = "\n\n".join(
        result["text"] for result in results
    ) if results else "Nie znaleziono odpowiednich fragmentów dokumentów."

    history = history or []

    history_text = "\n".join(
        f"{'Użytkownik' if message['role'] == 'user' else 'Asystent'}: {message['content']}"
        for message in history
    )

    # Build prompt
    prompt = f"""
    Jesteś pomocnym asystentem odpowiadającym na pytania na podstawie dostarczonych dokumentów.

    Odpowiadaj naturalnie i poprawnie po polsku.
    Zachowuj powszechnie używane angielskie terminy techniczne,
    jeśli brzmią naturalniej niż ich polskie odpowiedniki.
    Opieraj odpowiedzi na informacjach zawartych w kontekście.
    Jeśli kontekst nie zawiera odpowiedzi na pytanie, poinformuj o tym użytkownika.

       Zasady formatowania odpowiedzi:
    - Używaj Markdown do formatowania odpowiedzi.
    - Nie umieszczaj całej odpowiedzi wewnątrz bloku kodu.
    - Nie używaj zewnętrznych bloków ```markdown.
    - Nagłówki zapisuj za pomocą ## lub ###.
    - Listy zapisuj za pomocą - lub numeracji.
    - Fragmenty kodu umieszczaj w osobnych blokach kodu,
      używając odpowiedniego oznaczenia języka, np. ```python.
    - Nie umieszczaj tekstu opisowego wewnątrz bloków kodu.
    - Nie dodawaj znaczników Markdown, jeśli nie są potrzebne.

    Historia rozmowy:
    {history_text if history_text else "To początek rozmowy."}

    Kontekst:
    {context}

    Pytanie:
    {query}

    Odpowiedź:
    """

    # Generate answer
    answer = generate_response(prompt)

    # Prepare sources
    sources = [
        {
            "filename": result["metadata"].get("filename", "Unknown"),
            "document_id": result["metadata"]["document_id"],
            "chunk_index": result["metadata"]["chunk_index"],
            "text": result["text"],
            "distance": round(result["distance"], 4)
        }
        for result in results
    ]

    return {
        "query": query,
        "answer": answer,
        "sources": sources
    }