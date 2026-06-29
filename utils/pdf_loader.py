from langchain_community.document_loaders import PyPDFLoader


def load_pdf(pdf_path):
    """
    Load a single PDF.
    """
    loader = PyPDFLoader(pdf_path)
    return loader.load()


def load_multiple_pdfs(pdf_paths):
    """
    Load multiple PDFs into one document list.
    """
    documents = []

    for pdf in pdf_paths:
        loader = PyPDFLoader(pdf)
        documents.extend(loader.load())

    return documents