
from routing.router import handle_question


def main():

    question = "What is the salary revision policy?"

    # Test as Employee
    print("\n========== EMPLOYEE TEST ==========")

    employee_answer = handle_question(
        question,
        "employee"
    )

    print("\nEmployee Answer:")
    print(employee_answer)

    # Test as HR
    print("\n========== HR TEST ==========")

    hr_answer = handle_question(
        question,
        "hr"
    )

    print("\nHR Answer:")
    print(hr_answer)


if __name__ == "__main__":
    main()
