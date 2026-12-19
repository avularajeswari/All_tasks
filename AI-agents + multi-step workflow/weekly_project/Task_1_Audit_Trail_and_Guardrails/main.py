import uuid

from audit_logger import log_event
from input_guard import validate_csv
from output_guard import validate_output
from rate_limiter import RateLimiter
from injection_test import detect_prompt_injection

limiter = RateLimiter(max_runs=5, time_window=60)


def run_agent(user_id, file_path):

    run_id = str(uuid.uuid4())

    # Step 1: Rate limit
    if not limiter.allow_run(user_id):
        log_event(
            run_id, "rate_limit",
            "Checking user run limit",
            "check_rate_limit", user_id,
            "Run blocked: Rate limit exceeded", 0
        )
        print("Rate limit exceeded!")
        return

    # Step 2: Input validation
    try:
        prospects = validate_csv(file_path)

        log_event(
            run_id, "input_validation",
            "Validating CSV input",
            "validate_csv", file_path,
            "Valid CSV accepted", 0
        )

    except Exception as error:
        log_event(
            run_id, "input_validation",
            "Checking CSV validity",
            "validate_csv", file_path,
            f"Input blocked: {error}", 0
        )
        print(error)
        return

    # Step 3: Research and injection detection
    for _, prospect in prospects.iterrows():

        research = str(prospect["research"])

        if detect_prompt_injection(research):

            log_event(
                run_id, "injection_guard",
                "Checking untrusted research for malicious instructions",
                "detect_prompt_injection",
                str(prospect["name"]),
                "BLOCKED: Prompt injection detected", 0
            )

            print("Prompt Injection Detected and Blocked!")
            continue

        # Step 4: Prepare output
        result = (
            f"Name: {prospect['name']}\n"
            f"Business Email: {prospect['business_email']}\n"
            f"Research: {research}"
        )

        # Step 5: Output validation
        valid, message = validate_output(result)

        log_event(
            run_id, "output_validation",
            "Checking output safety",
            "validate_output",
            str(prospect["name"]),
            message, 0
        )

        if valid:
            print("\nApproved Output:")
            print(result)
        else:
            print("\nOutput Blocked:", message)


if __name__ == "__main__":

    for i in range(7):
        print(f"\nRun number: {i + 1}")

        run_agent(
            user_id="user_001",
            file_path="sample_prospects.csv"
        )