
from retriever import answer_question

question = "What is the salary revision policy?"

print("\n========== EMPLOYEE TEST ==========")

employee_answer = answer_question(
    question,
    "employee"
)

print("\nEmployee result:", employee_answer)


print("\n========== HR TEST ==========")

hr_answer = answer_question(
    question,
    "hr"
)

print("\nHR result:", hr_answer)
