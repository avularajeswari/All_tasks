
# Golden Dataset - Validation Note

## Dataset Overview

Total questions: 30

- PDF questions: 15
- CSV questions: 8
- SQL questions: 7
- Unanswerable questions: 5

## Answer Validation

### PDF
Used PyMuPDF to extract text from sample.pdf.
Checked answers against the extracted PDF text.
Verified page numbers against the actual PDF pages.

### CSV
Used employees.csv.
Checked employee names, departments, experience and cities against CSV records.

### SQL
Used employees.db.
Verified employee information using SQLite queries.

## Unanswerable Questions

Included 5 questions whose answers are not available in the source data.

Expected answer: I don't know

## Technical Validation

Executed:

python validate_golden.py

Result:
- Total records: 30
- PDF: 15
- CSV: 8
- SQL: 7
- Unanswerable: 5

Validation result: SUCCESS

## Peer Review

Reviewer name:
Review date:
Questions reviewed: 10
Feedback:
Corrections made:
Final review result:
