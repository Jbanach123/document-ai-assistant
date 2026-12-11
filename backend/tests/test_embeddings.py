
from app.embeddings import generate_embeddings

texts = [
    "Python is a programming language.",
    "Python is used for software development.",
    "The weather is sunny today."
]

embeddings = generate_embeddings(texts)

print("Number of embeddings:", len(embeddings))
print("Vector dimensions:", len(embeddings[0]))
print("First embedding:", embeddings[0][:5])