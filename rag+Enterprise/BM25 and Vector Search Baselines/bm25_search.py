
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi


# Load chunks from JSON file
CHUNKS_PATH = Path(__file__).resolve().parent / "data" / "chunks.json"

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)


# Tokenization: convert text into lowercase words
def tokenize(text):
    return re.findall(r"\b[\w-]+\b", text.lower())


# Create BM25 index using all document chunks
tokenized_chunks = [
    tokenize(chunk["content"])
    for chunk in chunks
]

bm25_index = BM25Okapi(tokenized_chunks)


# BM25 search function
def bm25_search(query, k=3):

    query_tokens = tokenize(query)

    scores = bm25_index.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:k]:

        results.append({
            "chunk_id": chunks[index]["chunk_id"],
            "source": chunks[index]["source"],
            "content": chunks[index]["content"],
            "score": round(float(scores[index]), 4)
        })

    return results


# Test BM25 search
if __name__ == "__main__":

    question = "What is the annual leave policy?"

    results = bm25_search(question, k=3)

    print("\n========== BM25 SEARCH RESULTS ==========")

    print("\nQuestion:", question)

    for result in results:

        print("\nChunk ID:", result["chunk_id"])
        print("Source:", result["source"])
        print("Score:", result["score"])
        print("Content:", result["content"])
