# Week 6 – Day 5: Sales Outreach Agent Demo

**Duration: 7 minutes**

### 1. Introduction (0:00–1:00)

"Good morning. Today I am demonstrating my AI-powered Sales Outreach Agent.

This project automates prospect research and personalised email drafting. It also includes human approval, CRM logging, audit tracking and security guardrails."

### 2. Upload CSV (1:00–2:00)

"I will upload a CSV file containing prospect information.

The system validates the CSV and identifies valid and invalid records. Invalid email addresses are rejected."

Show the CSV upload and validation results.

### 3. Research and email drafting (2:00–3:00)

"The agent processes valid prospects, performs research and prepares personalised email drafts."

Show the generated drafts.

### 4. Approval dashboard (3:00–4:00)

"Every email requires human review before approval.

I can approve, edit or reject a draft."

Demonstrate:
- Approve the Acme draft.
- Show the rejected DataPro draft.

### 5. CRM logging (4:00–5:00)

"When I approve an email, the system records the activity in the mock CRM.

Rejected emails are not added to the CRM."

Show the CRM log.

### 6. Audit and security (5:00–6:00)

"The system records approval and rejection events in the audit log.

It also includes prompt-injection protection and rate limiting."

Show the prompt-injection test and rate-limit test results.

### 7. Conclusion (6:00–7:00)

"This project demonstrates an automated but controlled sales outreach workflow.

Human approval, audit tracking, CRM integration and security checks help make the workflow safer and more reliable.

Thank you."

## Questions from the trainer

**Q: What if the agent sends the wrong email?**

A: The draft must be reviewed by a human before approval. The reviewer can edit or reject it. The current project uses mock email/CRM behaviour rather than sending real emails.

**Q: How do you stop runaway costs?**

A: The project includes a per-user rate limit of five requests per hour. The current CSV workflow uses template-based drafting, so it does not require LLM API calls for that workflow.
