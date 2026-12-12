
import asyncio
import random
import time

# Maximum retries allowed per tool
MAX_RETRIES = 2

# False = Random failure
# True = Always fail (for retry-limit testing)
ALWAYS_FAIL = False


# =====================================
# 1. THREE ASYNC MOCK TOOLS
# =====================================

async def tool_1():
    await asyncio.sleep(1)
    return "Tool 1 completed successfully"


async def tool_2():
    await asyncio.sleep(1)

    if ALWAYS_FAIL or random.random() < 0.5:
        raise TimeoutError("timeout")

    return "Tool 2 completed successfully"


async def tool_3():
    await asyncio.sleep(1)
    return "Tool 3 completed successfully"


# =====================================
# 2. SEQUENTIAL EXECUTION
# =====================================

async def run_sequentially():

    print("\nRunning tools sequentially...")

    start = time.perf_counter()

    results = []

    for tool in [tool_1, tool_2, tool_3]:

        try:
            result = await tool()
            results.append(result)

        except Exception as error:
            results.append(f"Error: {error}")

    end = time.perf_counter()

    print("Sequential results:", results)

    return end - start


# =====================================
# 3. PARALLEL EXECUTION
# =====================================

async def run_parallel():

    print("\nRunning tools in parallel...")

    start = time.perf_counter()

    results = await asyncio.gather(
        tool_1(),
        tool_2(),
        tool_3(),
        return_exceptions=True
    )

    end = time.perf_counter()

    for index, result in enumerate(results, start=1):

        if isinstance(result, Exception):

            print(f"Tool {index} failed: {result}")

            print(
                "Observation sent to LLM:",
                str(result)
            )

        else:

            print(f"Tool {index} result: {result}")

    return end - start, results


# =====================================
# 4. MOCK LLM DECISION
# =====================================

def mock_llm_decision(observation, retry_count):

    print("LLM received observation:", observation)

    if retry_count <= MAX_RETRIES:

        print(f"LLM decision: Retry {retry_count}")

        return "retry"

    return "stop"


# =====================================
# 5. ERROR RECOVERY AND RETRY
# =====================================

async def retry_tool(tool, tool_name):

    retries = 0

    while True:

        try:

            print(f"\nExecuting {tool_name}...")

            result = await tool()

            print(
                f"{tool_name} succeeded:",
                result
            )

            return result

        except Exception as error:

            observation = str(error)

            print(
                f"{tool_name} failed: {observation}"
            )

            # Send error observation to mock LLM
            retries += 1

            decision = mock_llm_decision(
                observation,
                retries
            )

            if decision == "stop":

                print(
                    f"{tool_name}: maximum retries reached"
                )

                return None

            await asyncio.sleep(0)


# =====================================
# 6. MAIN AGENT PROGRAM
# =====================================

async def main():

    print("=" * 45)
    print("PARALLEL EXECUTION AND ERROR RECOVERY")
    print("=" * 45)

    # Sequential execution
    sequential_time = await run_sequentially()

    # Parallel execution
    parallel_time, results = await run_parallel()

    # Performance comparison
    print("\n========== PERFORMANCE ==========")

    print(f"Sequential: {sequential_time:.1f} s")
    print(f"Parallel: {parallel_time:.1f} s")

    # Error recovery
    print("\n========== ERROR RECOVERY ==========")

    tools = {
        1: tool_1,
        2: tool_2,
        3: tool_3
    }

    for index, result in enumerate(results, start=1):

        if isinstance(result, Exception):

            await retry_tool(
                tools[index],
                f"Tool {index}"
            )

    print("\nAgent execution completed.")


# =====================================
# 7. PROGRAM ENTRY POINT
# =====================================

if __name__ == "__main__":

    asyncio.run(main())
