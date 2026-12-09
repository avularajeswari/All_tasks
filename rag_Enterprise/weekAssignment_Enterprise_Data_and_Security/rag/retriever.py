
from sentence_transformers import SentenceTransformer, util

from rag.document_loader import load_documents, split_documents
from security.access_control import filter_chunks


# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_documents(query, role, top_k=3):

    # Step 1: Validate role
    if role.lower() not in ["employee", "hr"]:
        raise PermissionError("Unauthorized role")

    # Step 2: Load documents
    documents = load_documents()

    # Step 3: Convert documents into chunks
    chunks = split_documents(documents)

    # Step 4: Apply RBAC BEFORE retrieval
    authorized_chunks = filter_chunks(role, chunks)

    # No authorized documents available
    if not authorized_chunks:
        return []

    # Step 5: Generate embeddings
    contents = [chunk["content"] for chunk in authorized_chunks]

    document_embeddings = model.encode(
        contents,
        convert_to_tensor=True
    )

    query_embedding = model.encode(
        query,
        convert_to_tensor=True
    )

    # Step 6: Calculate semantic similarity
    scores = util.cos_sim(
        query_embedding,
        document_embeddings
    )[0]

    # Step 7: Rank relevant chunks
    results = []

    for index, score in enumerate(scores):

        similarity = float(score)

        if similarity >= 0.35:

            results.append({
                "source": authorized_chunks[index]["source"],
                "content": authorized_chunks[index]["content"],
                "score": similarity
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    question = "What is the salary revision policy?"

    print("\nEMPLOYEE SEARCH")

    employee_results = retrieve_documents(
        question,
        "employee"
    )

    if not employee_results:
        print("I don't know")
    else:
        for result in employee_results:
            print("Source:", result["source"])
            print("Content:", result["content"])

    print("\nHR SEARCH")

    hr_results = retrieve_documents(
        question,
        "hr"
    )

    if not hr_results:
        print("I don't know")
    else:
        for result in hr_results:
            print("Source:", result["source"])
            print("Content:", result["content"])
