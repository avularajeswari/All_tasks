
import matplotlib.pyplot as plt
import numpy as np

variants = ["Variant A", "Variant B", "Variant C"]

faithfulness = [96.67, 96.67, 93.33]
answer_relevancy = [80.97, 84.54, 77.29]
retrieval_precision = [98.25, 95.92, 97.61]
context_recall = [100, 100, 100]

x = np.arange(len(variants))
width = 0.19

plt.figure(figsize=(10, 6))

plt.bar(x - 1.5*width, faithfulness, width, label="Faithfulness")
plt.bar(x - 0.5*width, answer_relevancy, width, label="Answer Relevancy")
plt.bar(x + 0.5*width, retrieval_precision, width, label="Retrieval Precision")
plt.bar(x + 1.5*width, context_recall, width, label="Context Recall")

plt.xticks(x, variants)
plt.ylabel("Score (%)")
plt.title("RAG Configuration Comparison")
plt.ylim(0, 115)
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig("rag_metrics_comparison.png", dpi=300)
plt.show()
