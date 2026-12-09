import os


def load_documents(folder_path):

    documents = []

    for filename in os.listdir(folder_path):

        if filename.endswith(".txt"):

            file_path = os.path.join(folder_path, filename)

            with open(file_path, "r", encoding="utf-8") as file:

                text = file.read()

                documents.append({
                    "filename": filename,
                    "text": text
                })

    return documents