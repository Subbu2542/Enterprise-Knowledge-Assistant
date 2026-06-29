from utils.pdf_loader import load_pdf
from utils.text_splitter import split_documents
from utils.embeddings import get_embedding_model
from utils.vector_store import create_vector_store
from utils.rag_pipeline import ask_question

documents = load_pdf("data/sample.pdf")

chunks = split_documents(documents)

embedding_model = get_embedding_model()

vector_store = create_vector_store(chunks, embedding_model)

answer, docs = ask_question(
    vector_store,
    "What programming languages does the candidate know?"
)

print("\nANSWER:\n")
print(answer)

print("\nSOURCE DOCUMENTS:\n")


for i, doc in enumerate(docs, start=1):
    print(f"\nSource {i}")
    print(f"File : {doc.metadata['source']}")
    print(f"Page : {doc.metadata['page'] + 1}")