import ollama

text = "Punting assists means deprioritizing assists in fantasy basketball."

response = ollama.embed(model="embeddinggemma", input=text)

embedding = response["embeddings"][0]

print("Embedding dimensions:", len(embedding))
print("First five values:", embedding[:5])
