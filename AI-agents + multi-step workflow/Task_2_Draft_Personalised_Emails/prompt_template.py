
COMPANY_NAME = "Northstar Outreach"

COMPANY_PITCH = (
    "Northstar Outreach helps teams organize prospect research "
    "and prepare personalized outreach using research-grounded workflows."
)


def create_email_prompt(
    company,
    contact_name,
    industry,
    research_notes
):
    prompt = f"""
You are a professional B2B email writer.

Create a personalized email using these inputs.

Prospect company: {company}
Contact name: {contact_name}
Industry: {industry}

Research notes:
{research_notes or "No research available."}

Our company: {COMPANY_NAME}

Fixed company pitch:
{COMPANY_PITCH}

RULES:
1. Address the contact by name.
2. Use research notes for company-specific personalization.
3. Never invent company facts, achievements, problems,
   revenue, customers or business needs.
4. Use industry only as context. Do not present
   unsupported industry-related facts as verified.
5. If research notes are missing, write a general email.
6. Include our fixed company pitch.
7. Return exactly these fields:
   - subject
   - body
   - personalisation_points

Return structured output.
"""
    return prompt
