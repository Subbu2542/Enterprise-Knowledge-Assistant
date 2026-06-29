import os
import time
import streamlit as st

from utils.pdf_loader import load_pdf
from utils.text_splitter import split_documents
from utils.embeddings import get_embedding_model
from utils.vector_store import create_vector_store
from utils.rag_pipeline import ask_question
from utils.file_manager import save_uploaded_files
from utils.keyword_search import search_documents


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "vector_store": None,
    "documents": [],
    "documents_processed": False,
    "chat_history": [],
    "total_documents": 0,
    "total_pages": 0,
    "total_chunks": 0,
    "processing_time": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("📂 Enterprise Documents")

    uploaded_files = st.file_uploader(
        "Upload PDF Files",
        type=["pdf"],
        accept_multiple_files=True
    )

    process = st.button(
        "📄 Process Documents",
        use_container_width=True
    )

    st.divider()

    st.subheader("📊 Status")

    if st.session_state.documents_processed:

        st.success("🟢 Ready")

        st.write(f"📄 Documents : {st.session_state.total_documents}")
        st.write(f"📖 Pages : {st.session_state.total_pages}")
        st.write(f"🧩 Chunks : {st.session_state.total_chunks}")
        st.write(f"💬 Chats : {len(st.session_state.chat_history)}")
        st.write(f"⏱ Time : {st.session_state.processing_time:.2f} sec")

    else:

        st.warning("🟡 Waiting for documents")

    st.divider()

    if st.button(
        "🗑 Clear Chat",
        use_container_width=True
    ):
        st.session_state.chat_history = []
        st.rerun()

    if st.button(
        "♻ Reset Documents",
        use_container_width=True
    ):

        st.session_state.vector_store = None
        st.session_state.documents = []
        st.session_state.documents_processed = False
        st.session_state.total_documents = 0
        st.session_state.total_pages = 0
        st.session_state.total_chunks = 0
        st.session_state.processing_time = 0

        st.rerun()


# --------------------------------------------------
# PROCESS DOCUMENTS
# --------------------------------------------------

if process:

    if not uploaded_files:

        st.warning("Please upload at least one PDF.")
        st.stop()

    start = time.time()

    # Remove duplicate uploads
    unique = {}

    for file in uploaded_files:
        unique[file.name] = file

    uploaded_files = list(unique.values())

    all_documents = []

    progress = st.progress(0)

    with st.spinner("📄 Processing documents..."):

        progress.progress(10)

        saved_files = save_uploaded_files(uploaded_files)

        progress.progress(20)

        for file_path in saved_files:

            docs = load_pdf(file_path)

            all_documents.extend(docs)

        progress.progress(40)

        chunks = split_documents(all_documents)

        progress.progress(60)

        embedding_model = get_embedding_model()

        progress.progress(80)

        vector_store = create_vector_store(
            chunks,
            embedding_model
        )

        progress.progress(100)

    st.session_state.vector_store = vector_store
    st.session_state.documents = all_documents
    st.session_state.documents_processed = True

    st.session_state.total_documents = len(uploaded_files)
    st.session_state.total_pages = len(all_documents)
    st.session_state.total_chunks = len(chunks)
    st.session_state.processing_time = time.time() - start

    st.success(
        f"✅ Successfully processed {len(uploaded_files)} document(s)."
    )



# --------------------------------------------------
# MAIN PAGE
# --------------------------------------------------

st.title("🤖 Enterprise Knowledge Assistant")

st.caption(
    "Upload enterprise documents and ask questions using Retrieval-Augmented Generation (RAG)."
)

st.divider()

# --------------------------------------------------
# ASSISTANT MODE
# --------------------------------------------------

mode = st.selectbox(
    "Choose Assistant Mode",
    [
        "Answer Questions",
        "Summarize",
        "Generate Interview Questions",
        "Explain Like Beginner"
    ]
)

st.divider()

# --------------------------------------------------
# KEYWORD SEARCH
# --------------------------------------------------

st.subheader("🔍 Keyword Search")

keyword = st.text_input(
    "Enter a keyword"
)

search = st.button(
    "Search Document"
)

if search:

    if not st.session_state.documents_processed:

        st.warning("Please process documents first.")

    elif keyword.strip() == "":

        st.warning("Please enter a keyword.")

    else:

        results = search_documents(
            st.session_state.documents,
            keyword
        )

        if len(results) == 0:

            st.error("No matching content found.")

        else:

            st.success(f"{len(results)} result(s) found.")

            for doc in results:

                source = os.path.basename(
                    doc.metadata["source"]
                )

                page = doc.metadata["page"] + 1

                with st.expander(
                    f"📄 {source} | Page {page}"
                ):

                    preview = doc.page_content.strip()

                    if len(preview) > 800:
                        preview = preview[:800] + "..."

                    st.write(preview)

st.divider()

# --------------------------------------------------
# QUESTION ANSWERING
# --------------------------------------------------

st.subheader("💬 Ask Questions")

question = st.text_input(
    "Ask anything about the uploaded documents"
)

ask = st.button(
    "🚀 Get Answer",
    use_container_width=True
)

if ask:

    if not st.session_state.documents_processed:

        st.warning("Please process documents first.")
        st.stop()

    if question.strip() == "":

        st.warning("Please enter a question.")
        st.stop()

    with st.spinner("Searching documents..."):

        answer, docs = ask_question(
            st.session_state.vector_store,
            question,
            mode
        )

    st.session_state.chat_history.append(
        {
            "question": question,
            "answer": answer,
            "sources": docs
        }
    )

# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

if st.session_state.chat_history:

    st.divider()

    st.header("💬 Conversation")

    # Build downloadable conversation
    conversation = ""

    for chat in st.session_state.chat_history:

        conversation += f"Question:\n{chat['question']}\n\n"
        conversation += f"Answer:\n{chat['answer']}\n\n"
        conversation += "-" * 80 + "\n\n"

    st.download_button(
        label="📥 Download Full Conversation",
        data=conversation,
        file_name="conversation.txt",
        mime="text/plain"
    )

    st.divider()

    # Latest conversation first
    for chat in reversed(st.session_state.chat_history):

        with st.container(border=True):

            st.markdown("### 👤 You")
            st.write(chat["question"])

            st.markdown("### 🤖 Assistant")
            st.write(chat["answer"])

            st.download_button(
                label="⬇ Download Answer",
                data=chat["answer"],
                file_name="answer.txt",
                mime="text/plain",
                key=f"download_{hash(chat['question'])}"
            )

            st.markdown("### 📚 Source Documents")

            shown = set()

            for doc in chat["sources"]:

                source = os.path.basename(
                    doc.metadata["source"]
                )

                page = doc.metadata["page"] + 1

                score = doc.metadata.get("score", None)

                key = f"{source}_{page}"

                if key in shown:
                    continue

                shown.add(key)

                if score is not None:

                    title = (
                        f"📄 {source} | "
                        f"Page {page} | "
                        f"Similarity: {score:.2f}"
                    )

                else:

                    title = f"📄 {source} | Page {page}"

                with st.expander(title):

                    preview = doc.page_content.strip()

                    if len(preview) > 700:
                        preview = preview[:700] + "..."

                    st.write(preview)

    st.divider()

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "Enterprise Knowledge Assistant | "
    "Powered by Streamlit • LangChain • FAISS • HuggingFace • Gemini 2.5 Flash"
)