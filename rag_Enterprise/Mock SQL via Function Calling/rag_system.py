
import os
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =====================================
# 1. POLICY DOCUMENT LOCATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent
POLICY_DIR = BASE_DIR / "policies"


# =====================================
# 2. LOAD POLICY DOCUMENTS
# =====================================

def load_documents():

    documents = []

    for filename in os.listdir(POLICY_DIR):

        if filename.endswith(".txt"):

            file_path = POLICY_DIR / filename

            with open(file_path, "r", encoding="utf-8") as file:

                content = file.read()

                documents.append({
                    "source": filename,
                    "content": content
                })

    return documents


# =====================================
# 3. RETRIEVE RELEVANT POLICY
# =====================================

def retrieve_policy(question):

    documents = load_documents()

    if not documents:
        return {
            "answer": "No policy documents found.",
            "source": None
        }

    # Extract document text
    texts = [doc["content"] for doc in documents]

    # Convert text into numerical vectors
    vectorizer = TfidfVectorizer(stop_words="english")

    document_vectors = vectorizer.fit_transform(texts)

    # Convert user question into a vector
    question_vector = vectorizer.transform([question])

    # Calculate similarity
    similarity_scores = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    # Find the most relevant document
    best_index = similarity_scores.argmax()

    best_score = similarity_scores[best_index]

    # Check whether a relevant document was found
    if best_score == 0:
        return {
            "answer": "No relevant HR policy found.",
            "source": None
        }

    best_document = documents[best_index]

    return {
        "answer": best_document["content"],
        "source": best_document["source"],
        "similarity_score": round(float(best_score), 3)
    }


# =====================================
# 4. TEST RAG SYSTEM
# =====================================

if __name__ == "__main__":

    question = "When is employee salary credited?"

    print("\nUSER QUESTION:")
    print(question)

    result = retrieve_policy(question)

    print("\nRAG ANSWER:")
    print(result["answer"])

    print("\nSOURCE USED:")
    print(result["source"])

    if result["source"]:
        print("\nSIMILARITY SCORE:")
        print(result["similarity_score"])
