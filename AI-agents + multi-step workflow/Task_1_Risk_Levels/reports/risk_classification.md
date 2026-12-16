
# Task 1 - Risk Classification

## Risk Classification Table

| Tool Name | Risk Level | Description |
|---|---|---|
| search_customer | READ | Search customer information |
| update_phone | WRITE | Update customer phone |
| delete_customer | DELETE_SEND | Delete customer |
| send_email | DELETE_SEND | Send an email |
| read_invoice | READ | Read invoice details |
| create_ticket | WRITE | Create support ticket |
| refund_payment | DELETE_SEND | Refund payment |
| export_report | READ | Export existing report |

## Security Policies

### READ
- Execute automatically.
- No approval required.

### WRITE
- Execute automatically.
- Generate execution log.
- Send notification.

### DELETE_SEND
- Never execute without explicit approval.
- Block execution when approval is missing.
- Execute only after approval.

## Concepts

1. Risk Classification
2. Least Privilege
3. Policy Enforcement
4. Explicit Approval
5. Security Testing
