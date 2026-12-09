
from ragas_config import judge_model, embedding_model

print("\nTesting Judge LLM...")

response = judge_model.invoke(
    "What is Retrieval-Augmented Generation? Explain in one sentence."
)

print("Judge LLM response:")
print(repr(response.content))

print("\nTesting Embedding Model...")

vector = embedding_model.embed_query(
    "What is Retrieval-Augmented Generation?"
)

print("Embedding test successful!")
print("Vector dimensions:", len(vector))
