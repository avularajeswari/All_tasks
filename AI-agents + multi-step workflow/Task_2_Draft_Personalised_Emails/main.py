
from database import (
    initialize_email_table,
    load_research,
    save_email
)

from email_generator import generate_email


RUN_ID = "run_2026_001"


# Sample contact names and industry context.
# Replace these illustrative contacts with actual contacts.
prospects = [
    {"company": "Google", "contact": "Alex Morgan", "industry": "Technology"},
    {"company": "Microsoft", "contact": "Sarah Johnson", "industry": "Software"},
    {"company": "Amazon", "contact": "David Smith", "industry": "E-commerce"},
    {"company": "Apple", "contact": "Emily Brown", "industry": "Technology"},
    {"company": "Meta", "contact": "James Wilson", "industry": "Technology"},
    {"company": "Netflix", "contact": "Sophia Davis", "industry": "Media"},
    {"company": "Tesla", "contact": "Daniel Miller", "industry": "Automotive"},
    {"company": "NVIDIA", "contact": "Olivia Taylor", "industry": "Technology"},
    {"company": "OpenAI", "contact": "Noah Anderson", "industry": "AI"},
    {"company": "NoResult Company", "contact": "Emma Thomas", "industry": "Unknown"}
]


def main():

    print("Starting Task 2: Personalised Email Drafting")
    print(f"Run ID: {RUN_ID}")

    initialize_email_table()

    research_data = load_research(RUN_ID)

    drafted = 0
    failed = 0

    for prospect in prospects:

        company = prospect["company"]
        contact = prospect["contact"]
        industry = prospect["industry"]

        print(f"\nGenerating email for {company}...")

        try:
            research_notes = research_data.get(company)

            draft = generate_email(
                company,
                contact,
                industry,
                research_notes
            )

            save_email(
                RUN_ID,
                company,
                contact,
                industry,
                draft
            )

            drafted += 1

            print("Status: DRAFT")
            print("Subject:", draft.subject)
            print("Email successfully saved.")

        except Exception as error:
            failed += 1
            print(f"Error for {company}: {error}")

    print("\n" + "=" * 45)
    print("TASK 2 COMPLETED")
    print(f"Total prospects: {len(prospects)}")
    print(f"Drafts created: {drafted}")
    print(f"Failed: {failed}")
    print(f"Run ID: {RUN_ID}")
    print("=" * 45)


if __name__ == "__main__":
    main()
