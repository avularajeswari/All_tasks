
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

before_file = BASE_DIR / "before_fix_scores.csv"
after_file = BASE_DIR / "after_fix_scores.csv"

output_file = BASE_DIR / "before_after_comparison.csv"

metrics = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
]

before = pd.read_csv(before_file)
after = pd.read_csv(after_file)

comparison = before[["question"]].copy()

for metric in metrics:
    comparison[f"{metric}_before"] = before[metric]
    comparison[f"{metric}_after"] = after[metric]
    comparison[f"{metric}_change"] = (
        after[metric] - before[metric]
    )

comparison.to_csv(output_file, index=False)

print("\nBEFORE VS AFTER COMPARISON")
print(comparison.to_string(index=False))

print("\nAVERAGE SCORE COMPARISON")

for metric in metrics:
    before_avg = before[metric].mean()
    after_avg = after[metric].mean()

    print(f"\n{metric}")
    print(f"Before: {before_avg:.4f}")
    print(f"After:  {after_avg:.4f}")
    print(f"Change: {after_avg - before_avg:+.4f}")

print("\nComparison saved to:", output_file)
