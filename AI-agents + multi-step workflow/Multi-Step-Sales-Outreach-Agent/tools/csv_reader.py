
import csv
import re


def load_prospects(file_path):

    valid_prospects = []
    total_rows = 0

    required_fields = [
        "company",
        "contact_name",
        "email",
        "industry",
        "size"
    ]

    # Open CSV file
    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):

            total_rows += 1

            # Check required fields
            missing_fields = [
                field for field in required_fields
                if not row.get(field, "").strip()
            ]

            # Validate email
            email = row.get("email", "").strip()

            email_pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

            valid_email = re.match(email_pattern, email)

            # Skip invalid rows
            if missing_fields or not valid_email:

                print(f"Invalid row {row_number}: {row}")

                if missing_fields:
                    print(f"Missing fields: {missing_fields}")

                continue

            # Add valid prospect
            valid_prospects.append(row)

    # Print summary
    invalid_count = total_rows - len(valid_prospects)

    print(
        f"\nLoaded {len(valid_prospects)} prospects "
        f"({invalid_count} invalid row skipped)"
    )

    return valid_prospects


# Main program
if __name__ == "__main__":

    prospects = load_prospects("data/prospects.csv")

    print("\nValid prospects:")

    for prospect in prospects:
        print(prospect)
