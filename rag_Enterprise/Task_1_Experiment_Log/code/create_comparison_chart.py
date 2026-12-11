
import pandas as pd
import matplotlib.pyplot as plt

# Load actual RAGAS comparison results
df = pd.read_csv("results/ragas_comparison.csv")

metrics = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall"
]

# Create grouped bar chart
df.set_index("variant")[metrics].plot(
    kind="bar",
    figsize=(10, 6),
    width=0.8
)

plt.title("RAGAS Comparison: Variants A, B and C")
plt.xlabel("Configuration Variant")
plt.ylabel("Average Score")
plt.ylim(0, 1.1)
plt.xticks(rotation=0)
plt.legend(title="Evaluation Metrics")
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()

# Save chart
plt.savefig("results/variant_comparison.png", dpi=300)
plt.show()

print("Chart saved: results/variant_comparison.png")
