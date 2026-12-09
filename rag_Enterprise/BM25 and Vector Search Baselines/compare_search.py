
import csv

from bm25_search import bm25_search
from vector_search import vector_search
from test_questions import questions


expected_sources = [
    "leave_policy.txt",
    "salary_policy.txt",
    "attendance_policy.txt",
    "leave_policy.txt",
    "attendance_policy.txt",
    "leave_policy.txt",
    "salary_policy.txt",
    "attendance_policy.txt",
    "leave_policy.txt",
    "attendance_policy.txt"
]

rows = []

for question, expected in zip(questions, expected_sources):

    bm25_results = bm25_search(question, k=3)
    vector_results = vector_search(question, k=3)

    bm25_hit = any(
        result["source"] == expected
        for result in bm25_results
    )

    vector_hit = any(
        result["source"] == expected
        for result in vector_results
    )

    rows.append({
        "Question": question,
        "BM25 hit (Y/N)": "Y" if bm25_hit else "N",
        "Vector hit (Y/N)": "Y" if vector_hit else "N"
    })


# Print final table
print("\n========== FINAL COMPARISON TABLE ==========")

print(f"{'Question':<65} {'BM25':<8} {'Vector'}")
print("-" * 90)

for row in rows:
    print(
        f"{row['Question']:<65} "
        f"{row['BM25 hit (Y/N)']:<8} "
        f"{row['Vector hit (Y/N)']}"
    )


# Save results to CSV
with open("results.csv", "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "Question",
            "BM25 hit (Y/N)",
            "Vector hit (Y/N)"
        ]
    )

    writer.writeheader()
    writer.writerows(rows)


print("\nResults saved successfully in results.csv")
