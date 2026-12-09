
questions = [
    # Exact keyword questions
    "What is policy number HR-204?",
    "What is policy number HR-305?",
    "What is policy number HR-410?",
    "Which policy mentions annual leave?",
    "Which policy mentions attendance?",

    # Meaning-based questions
    "How many days can employees take off every year?",
    "When do workers receive their monthly salary?",
    "How long should an employee work each day?",
    "Can unused vacation days be transferred to the next year?",
    "What should an employee do if they expect to arrive late?"
]


if __name__ == "__main__":

    print("\n========== TEST QUESTIONS ==========")

    for i, question in enumerate(questions, start=1):
        print(f"\n{i}. {question}")

    print("\nTotal questions:", len(questions))
