import os


def save_uploaded_files(uploaded_files):

    os.makedirs("uploads", exist_ok=True)

    saved_paths = []

    for file in uploaded_files:

        path = os.path.join(
            "uploads",
            file.name
        )

        with open(path, "wb") as f:
            f.write(file.getbuffer())

        saved_paths.append(path)

    return saved_paths