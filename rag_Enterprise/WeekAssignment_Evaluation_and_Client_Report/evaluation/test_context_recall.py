
import asyncio
from openai import AsyncOpenAI
from instructor import Mode
from ragas.llms import llm_factory
from ragas.metrics.collections import ContextRecall


async def main():
    client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        timeout=300,
    )

    llm = llm_factory(
        model="llama3.2:1b",
        provider="openai",
        client=client,
        mode=Mode.MD_JSON,
    )

    metric = ContextRecall(llm=llm)

    # Use a shorter prompt for the local model
    metric.prompt.examples = []
    metric.prompt.instruction = (
        "Check each statement in the answer against the context. "
        "Set attributed to 1 if supported, otherwise 0. "
        "Return a classification for every statement with a short reason."
    )

    question = "How many days of casual leave do employees receive?"

    reference = "Employees receive 12 days of casual leave per year."

    contexts = [
        "Employees are entitled to 12 days of casual leave per calendar year."
    ]

    print("Testing Context Recall...", flush=True)

    try:
        result = await asyncio.wait_for(
            metric.ascore(
                user_input=question,
                retrieved_contexts=contexts,
                reference=reference,
            ),
            timeout=300,
        )

        print("Context Recall score:", result.value, flush=True)

    except asyncio.TimeoutError:
        print("Context Recall timed out after 300 seconds.")

    except Exception as exc:
        print("Error:", repr(exc))

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
