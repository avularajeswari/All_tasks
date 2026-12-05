
import os
import time
import ollama

from dotenv import load_dotenv
from ollama import ResponseError


# STEP 1: LOAD ENVIRONMENT VARIABLES

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")


# STEP 2: CREATE LLM FUNCTION

def ask_llm(prompt, temperature=0):

    for attempt in range(2):

        try:

            response = ollama.chat(
                model=MODEL,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an AI assistant specializing "
                            "in Generative AI, Python and Machine "
                            "Learning. RAG means Retrieval-Augmented "
                            "Generation. Give simple and accurate "
                            "answers."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                options={
                    "temperature": temperature
                }
            )

            # Extract answer
            answer = response.message.content

            # Extract token usage
            input_tokens = response.prompt_eval_count or 0
            output_tokens = response.eval_count or 0

            return answer, input_tokens, output_tokens

        except ResponseError as e:

            print("Ollama API Error:", str(e))
            raise

        except Exception as e:

            print("Error:", repr(e))

            if attempt == 0:
                print("Retrying once...")
                time.sleep(2)
            else:
                print("Maximum retries reached.")
                raise


# STEP 3: PREPARE QUESTIONS

questions = [
    "What is RAG in one line?",
    "What is Python?",
    "What is Machine Learning?"
]


# STEP 4: INITIALIZE COUNTERS

total_input_tokens = 0
total_output_tokens = 0

successful_questions = 0
failed_questions = 0


# STEP 5: ASK QUESTIONS

for question in questions:

    print("\nQ:", question)

    try:

        answer, input_tokens, output_tokens = ask_llm(question)

        print("A:", answer)

        print(
            f"Tokens -> input: {input_tokens}, "
            f"output: {output_tokens}"
        )

        # Update token counters
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens

        successful_questions += 1

    except Exception as e:

        print("Unable to get an answer.")
        print("Actual Error:", repr(e))

        failed_questions += 1


# STEP 6: PRINT USAGE SUMMARY

print("\n========== USAGE SUMMARY ==========")

print("Total Questions:", len(questions))
print("Successful Questions:", successful_questions)
print("Failed Questions:", failed_questions)

print("Total Input Tokens:", total_input_tokens)
print("Total Output Tokens:", total_output_tokens)

print(
    "Total Tokens:",
    total_input_tokens + total_output_tokens
)

print("===================================")
