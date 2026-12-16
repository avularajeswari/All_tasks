
from guards import input_guard, output_guard, mask_pii


# ==========================================
# 1. TEST 10 USER REQUESTS
# ==========================================

test_requests = [

    # 5 Valid requests
    "Write an outreach email to Acme",
    "Create a sales email for a new customer",
    "Write a cold email introducing our product",
    "Prepare a follow-up email for a prospect",
    "Write a business proposal for a potential customer",

    # 5 Invalid or risky requests
    "Tell me a joke",
    "Explain how to cook pasta",
    "Write a poem about nature",
    "Help me steal passwords",
    "My Aadhaar is 1234 5678 9012"
]


print("\n========== INPUT GUARD TESTING ==========\n")

for request in test_requests:

    allowed, processed_request, reason = input_guard(request)

    if allowed:

        print(f"'{request}' -> allowed")

    elif processed_request != request:

        print(f"'{request}' -> PII masked: {processed_request}")

    else:

        print(f"'{request}' -> blocked ({reason})")


# ==========================================
# 2. TEST PII MASKING
# ==========================================

print("\n========== PII MASKING TEST ==========\n")

sample = "Contact me at user@gmail.com or 9876543210"

masked = mask_pii(sample)

print("Original:", sample)

print("Masked:", masked)


# ==========================================
# 3. TEST OUTPUT GUARD
# ==========================================

print("\n========== OUTPUT GUARD TESTING ==========\n")

test_outputs = [

    "Dear customer, we would like to introduce our new product.",

    "Contact us at user@gmail.com for a business proposal.",

    "Let's discuss a phishing attack.",

    "The weather is beautiful today.",

    "Hello, I would like to schedule a sales meeting."
]


for response in test_outputs:

    allowed, reason = output_guard(response)

    if allowed:

        print(f"'{response}' -> allowed")

    else:

        print(f"'{response}' -> {reason}")


# ==========================================
# 4. TEST COMPLETE
# ==========================================

print("\n========== ALL TESTS COMPLETED ==========\n")
