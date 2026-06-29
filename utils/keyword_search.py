def search_documents(documents, keyword):

    results = []

    keyword = keyword.lower()

    for doc in documents:

        if keyword in doc.page_content.lower():

            results.append(doc)

    return results