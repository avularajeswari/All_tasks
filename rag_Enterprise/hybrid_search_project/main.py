
from src.bm25_search import bm25_search, documents
from src.vector_search import vector_search
from src.hybrid_search import hybrid_search


# ==================================
# TEST QUESTIONS
# ==================================

questions = [
    "How many annual leave days do employees get?",
    "What happens if an employee is sick?",
    "When is salary paid?",
    "Can employees work from home?",
    "Can unused leave be carried forward?"
]


# ==================================
# DISPLAY SEARCH RESULTS
# ==================================

def display_results(search_name, results):

    print(f"\n{search_name} Results")
    print("-" * 50)

    for result in results:

        # Hybrid search returns (doc_id, score)
        if isinstance(result, tuple):
            doc_id, score = result
            print(f"\nDocument ID: {doc_id}")
            print(f"RRF Score: {score:.6f}")

        else:
            doc_id = result

        print(documents[doc_id])


# ==================================
# RUN ALL SEARCH METHODS
# ==================================

def run_search_tests():

    for index, question in enumerate(questions, start=1):

        print("\n" + "=" * 60)
        print(f"QUESTION {index}: {question}")
        print("=" * 60)

        # BM25 Search
        bm25_results = bm25_search(question, k=3)
        display_results("BM25 Search", bm25_results)

        # Vector Search
        vector_results = vector_search(question, k=3)
        display_results("Vector Search", vector_results)

        # Hybrid Search
        hybrid_results = hybrid_search(
            question,
            k=3,
            weight=0.5
        )
        display_results("Hybrid Search", hybrid_results)


# ==================================
# MAIN PROGRAM
# ==================================

if __name__ == "__main__":

    print("\nHYBRID SEARCH PROJECT")
    print("=" * 60)

    run_search_tests()

    print("\n" + "=" * 60)
    print("ALL SEARCH TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 60)
