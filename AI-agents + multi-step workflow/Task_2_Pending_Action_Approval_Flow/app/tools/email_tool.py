
def send_email(to: str):
    """
    Simulate sending an email.
    This function runs only after approval.
    """

    print(f"Email sent successfully to: {to}")

    return {
        "status": "success",
        "message": f"Email sent successfully to {to}"
    }
