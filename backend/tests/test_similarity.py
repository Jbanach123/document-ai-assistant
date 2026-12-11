from app.embeddings import generate_embeddings
from app.similarity import cosine_similarity

documents = [
    "Python is a programming language.",
    "Python is used to develop software.",
    "The weather is sunny today.",
]

query = "What is Python used for?"

# Generate embeddings for documents and the query
document_embeddings = generate_embeddings(documents)
query_embedding = generate_embeddings([query])[0]

# Calculate cosine similarity between the query and each document
results = []

for text, embedding in zip(documents, document_embeddings):
    score = cosine_similarity(query_embedding, embedding)
    results.append((text, score))

# Sort results by similarity score in descending order
results.sort(key=lambda x: x[1], reverse=True)

for text, score in results:
    print(f"{score:.4f} - {text}")
