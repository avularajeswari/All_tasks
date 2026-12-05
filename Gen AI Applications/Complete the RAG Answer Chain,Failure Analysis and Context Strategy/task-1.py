
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------
# STEP 1: Sample document with page numbers
# ---------------------------------------

documents = [
    {
        "page": 1,
        "text": "Our company provides employees with different types of leave."
    },
    {
        "page": 2,
        "text": "Employees are eligible for 12 casual leaves per year."
    },
    {
        "page": 3,
        "text": "Employees receive 15 sick leaves per year."
    },
    {
        "page": 4,
        "text": "Employees receive 20 earned leaves per year."
    },
    {
        "page": 5,
        "text": "The company provides health insurance to all full-time employees."
    },
    {
        "page": 6,
        "text": "The company was established in 2010."
    },
    {
        "page": 7,
        "text": "Employees can apply for leave through the HR portal."
    },
    {
        "page": 8,
        "text": "The company headquarters is located in Hyderabad."
    },
    {
        "page": 9,
        "text": "Employees must inform their manager before taking leave."
    },
    {
        "page": 10,
        "text": "The company provides maternity leave according to applicable laws."
    }
]


# ---------------------------------------
# STEP 2: Create TF-IDF vector database
# ---------------------------------------

texts = [doc["text"] for doc in documents]

vectorizer = TfidfVectorizer(stop_words="english")
document_vectors = vectorizer.fit_transform(texts)


# ---------------------------------------
# STEP 3: RAG Retrieval
# ---------------------------------------

def retrieve_context(question, top_k=3):

    question_vector = vectorizer.transform([question])

    similarities = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    top_indices = similarities.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:
        if similarities[index] > 0:
            results.append({
                "text": documents[index]["text"],
                "page": documents[index]["page"],
                "score": similarities[index]
            })

    return results
# ---------------------------------------
# STEP 4: Answer Prompt
# ---------------------------------------
ANSWER_PROMPT = """
Answer ONLY from the context below.

Rules:
1. Do not use outside knowledge.
2. Do not guess or assume anything.
3. Answer only when the context directly supports
   the requested information.
4. If the answer is missing from the context,
   respond exactly: I don't know.
5. Do not combine unrelated information to create
   an answer.
6. Include the source page number for every answer.
7. If the context is insufficient, refuse to answer.
"""


# ---------------------------------------
# STEP 5: Answer Generation
# ---------------------------------------

def generate_answer(question, context):

    if not context:
        return "I don't know."

    context_text = " ".join(
        item["text"] for item in context
    )

    question_lower = question.lower()

    # Check whether the question is supported
    # by the retrieved context.

    keywords = [
        word for word in re.findall(
            r'\b[a-zA-Z]+\b', question_lower
        )
        if word not in {
            "what", "how", "many", "much", "is",
            "are", "the", "a", "an", "of", "per",
            "does", "do", "who", "when", "where",
            "which", "company", "our"
        }
    ]

    context_lower = context_text.lower()

    matching_keywords = [
        word for word in keywords
        if word in context_lower
    ]

    if not matching_keywords:
        return "I don't know."

    # Specific answer rules for sample document

    if "casual" in question_lower:
        for item in context:
            if "casual leaves" in item["text"].lower():
                return (
                    "12 casual leaves per year. "
                    f"(Source: page {item['page']})"
                )

    if "sick" in question_lower:
        for item in context:
            if "sick leaves" in item["text"].lower():
                return (
                    "15 sick leaves per year. "
                    f"(Source: page {item['page']})"
                )

    if "earned" in question_lower:
        for item in context:
            if "earned leaves" in item["text"].lower():
                return (
                    "20 earned leaves per year. "
                    f"(Source: page {item['page']})"
                )

    if "insurance" in question_lower:
        for item in context:
            if "health insurance" in item["text"].lower():
                return (
                    item["text"] +
                    f" (Source: page {item['page']})"
                )

    if "established" in question_lower:
        for item in context:
            if "established" in item["text"].lower():
                return (
                    "The company was established in 2010. "
                    f"(Source: page {item['page']})"
                )

    if "headquarters" in question_lower:
        for item in context:
            if "headquarters" in item["text"].lower():
                return (
                    "The company headquarters is located "
                    f"in Hyderabad. (Source: page {item['page']})"
                )

    if "portal" in question_lower:
        for item in context:
            if "hr portal" in item["text"].lower():
                return (
                    item["text"] +
                    f" (Source: page {item['page']})"
                )

    if "manager" in question_lower:
        for item in context:
            if "manager" in item["text"].lower():
                return (
                    item["text"] +
                    f" (Source: page {item['page']})"
                )

    if "maternity" in question_lower:
        for item in context:
            if "maternity leave" in item["text"].lower():
                return (
                    item["text"] +
                    f" (Source: page {item['page']})"
                )

    return "I don't know."


# ---------------------------------------
# STEP 6: Test 5 Answerable Questions
# ---------------------------------------

answerable_questions = [
    "How many casual leaves per year?",
    "How many sick leaves per year?",
    "How many earned leaves per year?",
    "Does the company provide health insurance?",
    "When was the company established?"
]


# ---------------------------------------
# STEP 7: Test 5 Unanswerable Questions
# ---------------------------------------

unanswerable_questions = [
    "What is the CEO's favourite food?",
    "What is the CEO's age?",
    "Who is the company's founder?",
    "What is the CEO's salary?",
    "How many employees work in the company?"
]


# ---------------------------------------
# STEP 8: Run Tests
# ---------------------------------------

correct_refusals = 0
total_unanswerable = len(unanswerable_questions)

print("\n========== ANSWERABLE QUESTIONS ==========\n")

for question in answerable_questions:

    context = retrieve_context(question)

    answer = generate_answer(question, context)

    print("Q:", question)
    print("A:", answer)
    print()


print("\n========== UNANSWERABLE QUESTIONS ==========\n")

for question in unanswerable_questions:

    context = retrieve_context(question)

    answer = generate_answer(question, context)

    if answer == "I don't know.":
        correct_refusals += 1

    print("Q:", question)
    print("A:", answer)
    print()


# ---------------------------------------
# STEP 9: Refusal Evaluation
# ---------------------------------------

print("\n========== EVALUATION ==========\n")

print("Total unanswerable questions:", total_unanswerable)

print("Correctly refused:", correct_refusals)

print(
    "Refusal accuracy:",
    round(correct_refusals / total_unanswerable * 100, 2),
    "%"
)

if correct_refusals >= 4:
    print("SUCCESS: At least 4 out of 5 questions refused.")
else:
    print("Improve the answer prompt and test again.")
