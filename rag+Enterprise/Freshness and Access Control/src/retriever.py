
import re

from sentence_transformers import SentenceTransformer
from vector_store import get_collection


model = SentenceTransformer("all-MiniLM-L6-v2")

collection = get_collection()


def retrieve_documents(question, user_role):

    if user_role not in ["employee", "hr"]:
        raise ValueError("Invalid user role")

    question_embedding = model.encode(question).tolist()

    # Retrieve only public or role-authorized chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=5,
        where={
            "$or": [
                {"allowed_roles": "all"},
                {"allowed_roles": user_role}
            ]
        }
    )

    return results


def answer_question(question, user_role):

    results = retrieve_documents(question, user_role)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    # Find the salary revision information in authorized chunks
    for document, metadata in zip(documents, metadatas):

        # Check that this is salary revision information
        if (
            "salary" in document.lower()
            and "revision" in document.lower()
        ):

            # Extract the relevant sentence
            sentences = re.split(
                r'(?<=[.!?])\s+',
                " ".join(document.split())
            )

            for sentence in sentences:

                if (
                    "salary" in sentence.lower()
                    and "revision" in sentence.lower()
                ):

                    source = metadata.get(
                        "source",
                        metadata.get("filename", "Unknown")
                    )

                    page = metadata.get("page", "Unknown")

                    return (
                        f"{sentence.strip()} "
                        f"(Source: {source} p.{page})"
                    )

    return "I don't know."


if __name__ == "__main__":

    question = "What is the salary revision policy?"

    employee_answer = answer_question(
        question,
        "employee"
    )

    print(
        f"Role: employee -> '{employee_answer}'"
    )

    hr_answer = answer_question(
        question,
        "hr"
    )

    print(
        f"Role: hr -> '{hr_answer}'"
    )
