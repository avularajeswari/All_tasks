
import os
import time
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APITimeoutError, APIError

# Load API key from .env
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("API key not found. Check your .env file.")

client = OpenAI(api_key=api_key)


# Function to ask LLM
def ask_llm(prompt, temperature=0):

    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )

            return {
                "answer": response.choices[0].message.content,
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens
            }

        except (RateLimitError, APITimeoutError) as e:
            if attempt == 0:
                print("API error. Retrying once...")
                time.sleep(2)
            else:
                return {"error": str(e)}

        except APIError as e:
            return {"error": str(e)}


# Three different questions
questions = [
    "What is RAG in one line?",
    "What is Generative AI?",
    "What is prompt engineering?"
]

total_input = 0
total_output = 0

# Ask LLM and print results
for question in questions:

    result = ask_llm(question)

    print("\nQ:", question)

    if "error" in result:
        print("Error:", result["error"])
        continue

    print("A:", result["answer"])

    print(
        f"Tokens -> input: {result['input_tokens']}, "
        f"output: {result['output_tokens']}"
    )

    total_input += result["input_tokens"]
    total_output += result["output_tokens"]


# Usage summary
print("\n========== USAGE SUMMARY ==========")
print("Total Input Tokens:", total_input)
print("Total Output Tokens:", total_output)
print("Total Tokens Used:", total_input + total_output)
