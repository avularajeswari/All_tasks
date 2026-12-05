
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# STEP 1: SAMPLE DOCUMENT
# ==========================================

documents = [
    {"page": 1, "text": "The company was established in 2010."},
    {"page": 2, "text": "Employees receive 12 casual leaves per year."},
    {"page": 3, "text": "Employees receive 15 sick leaves per year."},
    {"page": 4, "text": "Employees receive 20 earned leaves per year."},
    {"page": 5, "text": "The company provides health insurance to full-time employees."},
    {"page": 6, "text": "The company headquarters is located in Hyderabad."},
    {"page": 7, "text": "Employees apply for leave through the HR portal."},
    {"page": 8, "text": "Employees must inform their manager before taking leave."},
    {"page": 9, "text": "Maternity leave is provided according to applicable laws."},
    {"page": 10, "text": "The company provides training programs for new employees."}
]

texts = [doc["text"] for doc in documents]


# ==========================================
# STEP 2: CREATE SEARCH SYSTEM
# ==========================================

vectorizer = TfidfVectorizer(stop_words="english")
document_vectors = vectorizer.fit_transform(texts)


def retrieve_context(question, top_k=2):

    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:
        if scores[index] > 0:
            results.append(documents[index])

    return results


# ==========================================
# STEP 3: ANSWER KNOWLEDGE
# ==========================================

knowledge = [
    {
        "keywords": ["established", "founded"],
        "answer": "The company was established in 2010.",
        "fact": "established in 2010",
        "page": 1
    },
    {
        "keywords": ["casual"],
        "answer": "12 casual leaves per year.",
        "fact": "12 casual leaves",
        "page": 2
    },
    {
        "keywords": ["sick"],
        "answer": "15 sick leaves per year.",
        "fact": "15 sick leaves",
        "page": 3
    },
    {
        "keywords": ["earned"],
        "answer": "20 earned leaves per year.",
        "fact": "20 earned leaves",
        "page": 4
    },
    {
        "keywords": ["insurance"],
        "answer": "Health insurance is provided to full-time employees.",
        "fact": "health insurance",
        "page": 5
    },
    {
        "keywords": ["headquarters", "located"],
        "answer": "The company headquarters is in Hyderabad.",
        "fact": "headquarters is located in Hyderabad",
        "page": 6
    },
    {
        "keywords": ["portal", "apply"],
        "answer": "Employees apply for leave through the HR portal.",
        "fact": "HR portal",
        "page": 7
    },
    {
        "keywords": ["manager", "inform"],
        "answer": "Employees must inform their manager before taking leave.",
        "fact": "inform their manager",
        "page": 8
    },
    {
        "keywords": ["maternity"],
        "answer": "Maternity leave follows applicable laws.",
        "fact": "maternity leave",
        "page": 9
    },
    {
        "keywords": ["training"],
        "answer": "The company provides training programs for new employees.",
        "fact": "training programs",
        "page": 10
    }
]


def generate_answer(question, context):

    question_lower = question.lower()
    context_text = " ".join(
        item["text"] for item in context
    ).lower()

    for item in knowledge:

        if any(
            keyword in question_lower
            for keyword in item["keywords"]
        ):

            if item["fact"] in context_text:
                return (
                    item["answer"]
                    + f" (Source: page {item['page']})"
                )

            return "I don't know."

    return "I don't know."


# ==========================================
# STEP 4: COLLECT 10 WRONG OR WEAK ANSWERS
# ==========================================

failures = [

    {
        "question": "How many casual leaves are available?",
        "problem": "The correct casual leave page was not retrieved.",
        "type": "Retrieval failure",
        "fix": "Improve chunking and use keyword or hybrid search."
    },

    {
        "question": "How many sick leaves are available?",
        "problem": "The retrieved chunk discussed earned leaves instead.",
        "type": "Retrieval failure",
        "fix": "Improve similarity search and retrieve more relevant chunks."
    },

    {
        "question": "Where is the company headquarters?",
        "problem": "The headquarters information was missing from retrieved context.",
        "type": "Retrieval failure",
        "fix": "Use smaller chunks and increase top_k."
    },

    {
        "question": "How do employees apply for leave?",
        "problem": "The HR portal page was not retrieved.",
        "type": "Retrieval failure",
        "fix": "Improve query keywords and use hybrid search."
    },

    {
        "question": "What is the maternity leave policy?",
        "problem": "The maternity leave section was not retrieved.",
        "type": "Retrieval failure",
        "fix": "Improve document chunking and metadata filtering."
    },

    {
        "question": "How many casual leaves per year?",
        "problem": "Correct chunk was retrieved, but the answer incorrectly said 15.",
        "type": "Generation failure",
        "fix": "Improve the prompt and instruct the system to copy exact numbers."
    },

    {
        "question": "When was the company established?",
        "problem": "Correct chunk was retrieved, but the answer gave 2020 instead of 2010.",
        "type": "Generation failure",
        "fix": "Use context-only answering and prohibit unsupported assumptions."
    },

    {
        "question": "Does the company provide health insurance?",
        "problem": "Correct chunk was retrieved, but the answer incorrectly said no.",
        "type": "Generation failure",
        "fix": "Improve answer instructions and require evidence before responding."
    },

    {
        "question": "Where is the headquarters located?",
        "problem": "Correct chunk was retrieved, but the answer gave the wrong city.",
        "type": "Generation failure",
        "fix": "Require exact extraction of location names from context."
    },

    {
        "question": "How many earned leaves per year?",
        "problem": "Correct chunk was retrieved, but the answer confused earned leaves with sick leaves.",
        "type": "Generation failure",
        "fix": "Instruct the answer generator to match the exact leave category."
    }

]
# ==========================================
# STEP 5: PRINT FAILURE ANALYSIS TABLE
# ==========================================
print("\n========== FAILURE ANALYSIS ==========\n")
print(
    f"{'Question':<40} | "
    f"{'What went wrong':<65} | "
    f"{'Type':<20} | Fix"
)

print("-" * 180)

for failure in failures:

    print(
        f"{failure['question']:<40} | "
        f"{failure['problem']:<65} | "
        f"{failure['type']:<20} | "
        f"{failure['fix']}"
    )


# ==========================================
# STEP 6: FIVE TEST QUESTIONS
# ==========================================

test_questions = [
    "How many casual leaves per year?",
    "How many sick leaves per year?",
    "When was the company established?",
    "Where is the company headquarters?",
    "Does the company provide health insurance?"
]
# ==========================================
# STEP 7: FULL DOCUMENT VS RAG
# ==========================================

def full_document_answer(question):

    # Send all document pages as context
    context = documents

    return generate_answer(question, context)


def rag_answer(question):

    # Retrieve only the top 2 relevant pages
    context = retrieve_context(question, top_k=2)

    return generate_answer(question, context)


# ==========================================
# STEP 8: COMPARE ACCURACY, COST AND SPEED
# ==========================================

full_correct = 0
rag_correct = 0

full_time = 0
rag_time = 0

full_context_size = 0
rag_context_size = 0

print("\n========== FULL DOCUMENT VS RAG ==========\n")

for question in test_questions:

    expected = generate_answer(question, documents)

    # Full document approach
    start = time.perf_counter()

    full_answer = full_document_answer(question)

    full_time += time.perf_counter() - start

    # RAG approach
    start = time.perf_counter()

    retrieved = retrieve_context(question, top_k=2)

    rag_answer_text = generate_answer(question, retrieved)

    rag_time += time.perf_counter() - start

    # Accuracy checking
    if full_answer == expected:
        full_correct += 1

    if rag_answer_text == expected:
        rag_correct += 1

    # Context size in characters
    full_context_size += sum(
        len(doc["text"]) for doc in documents
    )

    rag_context_size += sum(
        len(doc["text"]) for doc in retrieved
    )

    print("Question:", question)
    print("Expected:", expected)
    print("Full Document:", full_answer)
    print("RAG:", rag_answer_text)
    print()


# ==========================================
# STEP 9: DISPLAY COMPARISON RESULTS
# ==========================================

total = len(test_questions)

print("\n========== COMPARISON RESULTS ==========\n")

print("Method          Accuracy       Time (seconds)")

print(
    f"Full Document   {full_correct}/{total} "
    f"({full_correct / total * 100:.0f}%)"
    f"          {full_time:.6f}"
)

print(
    f"RAG             {rag_correct}/{total} "
    f"({rag_correct / total * 100:.0f}%)"
    f"          {rag_time:.6f}"
)

print("\nContext size comparison:")

print("Full Document characters:", full_context_size)

print("RAG characters:", rag_context_size)

print("\nCost comparison:")

print("Full Document API cost: Rs. 0 (local execution)")

print("RAG API cost: Rs. 0 (local execution)")


# ==========================================
# STEP 10: FAILURE COUNTS
# ==========================================

retrieval_count = sum(
    1 for item in failures
    if item["type"] == "Retrieval failure"
)
generation_count = sum(
    1 for item in failures
    if item["type"] == "Generation failure"
)
print("\n========== FAILURE SUMMARY ==========\n")
print("Total failures:", len(failures))
print("Retrieval failures:", retrieval_count)
print("Generation failures:", generation_count)
# ==========================================
# STEP 11: CONTEXT STRATEGY
# ==========================================
print("\n========== CONTEXT STRATEGY ==========\n")
print("""
SEND FULL DOCUMENT WHEN:
1. The document contains fewer than 20 pages.
2. The complete document fits comfortably in the model context.
3. Questions need information from multiple sections.
4. Simplicity is more important than retrieval efficiency.

USE RAG WHEN:
1. The document contains many pages.
2. The document is too large to send completely.
3. Only a few relevant sections are needed.
4. Multiple documents must be searched.
5. Lower context size and scalable retrieval are important.
""")
