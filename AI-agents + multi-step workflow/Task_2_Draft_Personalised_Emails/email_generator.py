
from email_models import EmailDraft
from prompt_template import COMPANY_NAME, COMPANY_PITCH, create_email_prompt


def generate_email(
    company,
    contact_name,
    industry,
    research_notes
):
    # Build the prompt
    prompt = create_email_prompt(
        company,
        contact_name,
        industry,
        research_notes
    )

    # Generate a controlled draft using the prompt inputs
    if research_notes:
        body = f"""
Hi {contact_name},

I am reaching out from {COMPANY_NAME}.

I reviewed the following research note recorded
for {company}:

"{research_notes}"

{COMPANY_PITCH}

I would be happy to introduce our approach
and explore whether it may be relevant.

Would you be available for a brief conversation?

Best regards,
{COMPANY_NAME}
"""

        points = [
            "Used the saved research note verbatim.",
            f"Addressed the email to {contact_name}.",
            f"Used {industry} as background context."
        ]

    else:
        body = f"""
Hi {contact_name},

I am reaching out from {COMPANY_NAME}.

{COMPANY_PITCH}

I do not have verified research notes about
{company}, so I have kept this introduction general.

Would you be available for a brief conversation?

Best regards,
{COMPANY_NAME}
"""

        points = [
            "No research notes were available.",
            "Kept the email general.",
            "Avoided unsupported company-specific claims."
        ]

    email_data = {
        "subject": f"A brief introduction for {company}",
        "body": body.strip(),
        "personalisation_points": points
    }

    # Validate structured output using Pydantic
    draft = EmailDraft(**email_data)

    # Grounding guardrail
    validate_grounding(draft, research_notes)

    return draft


def validate_grounding(draft, research_notes):

    if research_notes:
        if research_notes not in draft.body:
            raise ValueError(
                "Grounding failed: research note missing from email."
            )

    else:
        forbidden_phrases = [
            "I reviewed the following research note",
            "Your company achieved",
            "Your company generated"
        ]

        for phrase in forbidden_phrases:
            if phrase.lower() in draft.body.lower():
                raise ValueError(
                    f"Grounding failed: unsupported claim: {phrase}"
                )

    return True
