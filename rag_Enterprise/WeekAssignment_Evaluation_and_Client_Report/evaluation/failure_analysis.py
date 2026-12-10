
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_A_FILE = BASE_DIR / "reports" / "config_a_responses.csv"
CONFIG_B_FILE = BASE_DIR / "reports" / "config_b_responses.csv"
OUTPUT_FILE = BASE_DIR / "reports" / "failure_analysis.md"

# Load evaluation responses
config_a = pd.read_csv(CONFIG_A_FILE)
config_b = pd.read_csv(CONFIG_B_FILE)

# Questions selected for failure analysis
selected_questions = [
    {
        "index": 2,
        "number": 3,
        "issue": "Low answer relevancy in Config A (0.3552).",
        "failure_type": "Possible evaluation-model issue",
        "analysis": (
            "The answer correctly states that employees must protect "
            "confidential company information. The retrieved context "
            "contains this exact information. Config B also gives a "
            "correct answer. The low score may indicate an evaluator "
            "inconsistency rather than an actual retrieval or generation failure."
        )
    },
    {
        "index": 6,
        "number": 7,
        "issue": "Low context precision in Config A (0.4500).",
        "failure_type": "Retrieval failure",
        "analysis": (
            "Config A retrieves unrelated leave-policy content before "
            "the relevant salary-policy chunk. Config B retrieves salary "
            "information first. The answer itself is correct in both "
            "configurations. This indicates that Config A has a retrieval "
            "ranking problem."
        )
    },
    {
        "index": 7,
        "number": 8,
        "issue": "Faithfulness score of 0.0000 in Config A.",
        "failure_type": "Possible evaluation-model issue",
        "analysis": (
            "Both configurations answer that employees receive salary "
            "slips every month. The retrieved context explicitly supports "
            "this statement. The zero faithfulness score therefore appears "
            "inconsistent with the available evidence and should be "
            "reviewed rather than treated as a confirmed generation failure."
        )
    }
]

# Build report
report = [
    "# RAG Failure Analysis Report",
    "",
    "## Overview",
    "",
    "Three questions were selected for detailed investigation using "
    "the RAGAS scores and retrieved responses from both configurations.",
    "",
    "## Detailed findings",
    ""
]

for item in selected_questions:
    i = item["index"]

    row_a = config_a.iloc[i]
    row_b = config_b.iloc[i]

    report.extend([
        f"### Question {item['number']}",
        "",
        f"**Question:** {row_a['question']}",
        "",
        f"**Observed issue:** {item['issue']}",
        "",
        f"**Failure classification:** {item['failure_type']}",
        "",
        "**Config A answer:**",
        str(row_a["answer"]),
        "",
        "**Config B answer:**",
        str(row_b["answer"]),
        "",
        f"**Analysis:** {item['analysis']}",
        "",
        "---",
        ""
    ])

report.extend([
    "## Improvement decision",
    "",
    "**Selected improvement: Use Config B's reranking approach.**",
    "",
    "The salary-payment example shows that Config B places the relevant "
    "salary-policy information ahead of unrelated leave-policy content. "
    "This improves retrieval ordering and is consistent with Config B's "
    "higher overall context precision.",
    "",
    "## Conclusion",
    "",
    "Config B is the stronger configuration based on the completed "
    "15-question evaluation. The investigation identified a retrieval "
    "ranking issue in Config A. Two other low metric scores require "
    "cautious interpretation because the answers are supported by "
    "their retrieved contexts."
])

OUTPUT_FILE.write_text("\n".join(report), encoding="utf-8")

print("Failure analysis completed successfully.")
print(f"Report saved to: {OUTPUT_FILE}")
