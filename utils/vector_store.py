import os

from langchain_community.vectorstores import FAISS


VECTOR_DB_PATH = "vectorstore/faiss_index"


def create_vector_store(chunks, embedding_model):

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model
    )

    os.makedirs("vectorstore", exist_ok=True)

    vector_store.save_local(VECTOR_DB_PATH)

    return vector_store


def load_vector_store(embedding_model):

    if os.path.exists(VECTOR_DB_PATH):

        return FAISS.load_local(
            VECTOR_DB_PATH,
            embedding_model,
            allow_dangerous_deserialization=True
        )

    return None