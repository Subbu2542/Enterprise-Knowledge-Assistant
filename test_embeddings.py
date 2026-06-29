from utils.embeddings import get_embedding_model

embedding_model = get_embedding_model()

vector = embedding_model.embed_query("Hello World")

print("Vector Length:", len(vector))
print(vector[:10])