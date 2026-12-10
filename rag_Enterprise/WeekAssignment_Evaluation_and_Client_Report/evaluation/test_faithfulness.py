
import asyncio
from openai import AsyncOpenAI
from instructor import Mode
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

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

    metric = Faithfulness(llm=llm)

    question = "How many days of casual leave do employees receive?"
    answer = "Employees receive 12 days of casual leave per year."

    contexts = [
        "Employees are entitled to 12 days of casual leave per calendar year."
    ]

    print("Testing Faithfulness...", flush=True)

    try:
        result = await asyncio.wait_for(
            metric.ascore(
                user_input=question,
                response=answer,
                retrieved_contexts=contexts,
            ),
            timeout=300,
        )

        print("Faithfulness score:", result.value, flush=True)

    except asyncio.TimeoutError:
        print("Faithfulness timed out after 300 seconds.")

    except Exception as exc:
        print("Error:", repr(exc))

    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
