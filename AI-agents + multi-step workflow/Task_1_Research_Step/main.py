
import asyncio

from database import initialize_database
from research_step import run_research


async def main():

    run_id = "run_2026_001"

    prospects = [
        "Google",
        "Microsoft",
        "Amazon",
        "Apple",
        "Meta",
        "Netflix",
        "Tesla",
        "NVIDIA",
        "OpenAI",
        "NoResult Company"
    ]

    print("Starting Research Step...")
    print(f"Run ID: {run_id}")
    print(f"Total prospects: {len(prospects)}")
    print("Maximum concurrency: 3")
    print("-" * 40)

    initialize_database()

    researched, no_research = await run_research(
        prospects,
        run_id
    )

    print("-" * 40)
    print(
        f"Researched {researched}/{len(prospects)} "
        f"prospects ({no_research} no result)"
    )
    print(f"Run id: {run_id}")


if __name__ == "__main__":
    asyncio.run(main())
