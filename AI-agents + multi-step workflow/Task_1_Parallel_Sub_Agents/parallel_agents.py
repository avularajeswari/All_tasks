import asyncio
import time
import json
import os
from pathlib import Path

# Audit log file
AUDIT_FILE = Path("audit.jsonl")

# Set FAIL_AGENT=products to test failure handling
FAIL_AGENT = os.getenv("FAIL_AGENT", "")


# 1. Mock sub-agents
async def company_news_agent():
    await asyncio.sleep(3.0)

    if FAIL_AGENT == "news":
        raise Exception("Company news agent failed")

    return {
        "agent": "company_news",
        "result": "Company announced a new business partnership."
    }


async def products_agent():
    await asyncio.sleep(2.9)

    if FAIL_AGENT == "products":
        raise Exception("Products agent failed")

    return {
        "agent": "products",
        "result": "Company launched two new AI products."
    }


async def leadership_agent():
    await asyncio.sleep(3.2)

    if FAIL_AGENT == "leadership":
        raise Exception("Leadership agent failed")

    return {
        "agent": "leadership",
        "result": "The CEO announced a new growth strategy."
    }


# 2. Audit logging
def write_audit_log(agent_name, output, run_type):
    record = {
        "agent": agent_name,
        "run_type": run_type,
        "output": output,
        "timestamp": time.time()
    }

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


# 3. Safely execute each agent
async def run_agent(agent_function, run_type):
    agent_name = agent_function.__name__

    try:
        result = await agent_function()

        write_audit_log(agent_name, result, run_type)

        return result

    except Exception as error:
        failure = {
            "agent": agent_name,
            "error": str(error),
            "status": "failed"
        }

        write_audit_log(agent_name, failure, run_type)

        print(f"WARNING: {agent_name} failed: {error}")

        return failure


# 4. Sequential execution
async def run_sequential():
    print("\nStarting sequential execution...")

    start = time.perf_counter()

    agents = [
        company_news_agent,
        products_agent,
        leadership_agent
    ]

    results = []

    for agent in agents:
        result = await run_agent(agent, "sequential")
        results.append(result)

    total_time = time.perf_counter() - start

    return results, total_time


# 5. Parallel execution using asyncio.gather()
async def run_parallel():
    print("\nStarting parallel execution...")

    start = time.perf_counter()

    results = await asyncio.gather(
        run_agent(company_news_agent, "parallel"),
        run_agent(products_agent, "parallel"),
        run_agent(leadership_agent, "parallel")
    )

    total_time = time.perf_counter() - start

    return results, total_time


# 6. Mock final LLM aggregation call
async def final_llm_call(results):
    available_results = [
        item for item in results
        if "result" in item
    ]

    missing_agents = [
        item["agent"] for item in results
        if "error" in item
    ]

    # Mock LLM generating a combined summary
    summary = "Company Outreach Brief:\n"

    for item in available_results:
        summary += f"- {item['result']}\n"

    if missing_agents:
        summary += (
            "\nMissing information: "
            + ", ".join(missing_agents)
            + " agent could not provide its findings."
        )
    else:
        summary += "\nAll three sources provided information."

    print("\nFINAL LLM SUMMARY")
    print(summary)

    return summary


# 7. Main execution
async def main():

    print("PARALLEL SUB-AGENTS AND AGGREGATION")

    # Sequential execution
    sequential_results, sequential_time = await run_sequential()

    # Parallel execution
    parallel_results, parallel_time = await run_parallel()

    # Count successful agents
    success_count = sum(
        1 for item in parallel_results
        if "result" in item
    )

    # Final aggregation
    await final_llm_call(parallel_results)

    # Performance comparison
    print("\nPERFORMANCE COMPARISON")
    print(f"Sequential: {sequential_time:.1f} s")
    print(f"Parallel:   {parallel_time:.1f} s")

    print(
        f"\nSummary produced with "
        f"{success_count}/3 sources."
    )

    if parallel_time > 0:
        speedup = sequential_time / parallel_time
        print(f"Speedup: {speedup:.2f}x")


if __name__ == "__main__":
    asyncio.run(main())
