from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Load the model once at the start of the application
model = SentenceTransformer(MODEL_NAME)

def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Convert a list of text chunks into numerical embeddings.
    """
    if not texts:
        raise ValueError("Input list of texts is empty")

    embeddings = model.encode(texts)

    return embeddings.tolist()  # Convert to list of lists for JSON serialization