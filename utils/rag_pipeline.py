import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

def ask_question(vector_store, question, mode):

    results = vector_store.similarity_search_with_score(
    question,
    k=3
    )

    docs = []

    for doc, score in results:
        doc.metadata["score"] = score
        docs.append(doc)

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    if mode == "Answer Questions":

        instruction = """
Answer ONLY using the retrieved document context.

If the answer is not found in the document, reply exactly:
I couldn't find this information in the uploaded documents.
"""

    elif mode == "Summarize":

        instruction = """
Create a concise summary using ONLY the retrieved context.
Do not add outside knowledge.
"""

    elif mode == "Generate Interview Questions":

        instruction = """
Generate interview questions based ONLY on the retrieved context.
Do not introduce topics that are not present in the documents.
"""

    else:

        instruction = """
Explain the retrieved content in simple beginner-friendly language.
Use ONLY the retrieved context.
"""

    prompt = f"""
You are an Enterprise Knowledge Assistant.

{instruction}

Context:
{context}

Question:
{question}
"""

    llm = get_llm()

    response = llm.invoke(prompt)

    return response.content, docs