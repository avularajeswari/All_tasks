
import json
from collections import Counter

file_path = "golden_dataset/golden_30.jsonl"

records = []

with open(file_path, "r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as error:
            print(f"JSON error on line {line_number}: {error}")
            raise

print("Total records:", len(records))

# Check required fields
required_fields = {"question", "ground_truth", "source", "page"}

for number, record in enumerate(records, start=1):
    if set(record.keys()) != required_fields:
        print(f"Incorrect fields in record {number}")

# Count records by source
source_counts = Counter()

for record in records:
    if record["source"] == "sample.pdf":
        source_counts["PDF"] += 1
    elif record["source"] == "csv_data/employees.csv":
        source_counts["CSV"] += 1
    elif record["source"] == "sql_data/employees.db:employees":
        source_counts["SQL"] += 1
    else:
        source_counts["Unknown"] += 1

print("\nSource counts:")
for source, count in source_counts.items():
    print(source, ":", count)

# Count unanswerable questions
unknown_count = sum(
    1 for record in records
    if record["ground_truth"] == "I don't know"
)

print("\nUnanswerable questions:", unknown_count)

# Final checks
print("\nValidation result:")

if (
    len(records) == 30
    and source_counts["PDF"] == 15
    and source_counts["CSV"] == 8
    and source_counts["SQL"] == 7
    and unknown_count == 5
    and source_counts["Unknown"] == 0
    and all(set(r.keys()) == required_fields for r in records)
):
    print("SUCCESS: Dataset structure and counts are correct!")
else:
    print("FAILED: Please check the dataset.")
