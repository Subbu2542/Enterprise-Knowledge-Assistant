from utils.pdf_loader import load_pdf
from utils.text_splitter import split_documents
from utils.embeddings import get_embedding_model
from utils.vector_store import create_vector_store

# Step 1: Load PDF
documents = load_pdf("data/sample.pdf")

# Step 2: Split into chunks
chunks = split_documents(documents)

# Step 3: Create embedding model
embedding_model = get_embedding_model()

# Step 4: Build FAISS database
vector_store = create_vector_store(chunks, embedding_model)

print("✅ Vector database created successfully!")

print(f"Total Chunks Stored: {vector_store.index.ntotal}")