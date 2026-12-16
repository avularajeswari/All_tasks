
# Task 1 - Risk Levels

## Project Overview

This project implements a risk-based tool execution system.

Every tool is assigned one of three risk levels:

- READ
- WRITE
- DELETE_SEND

## Features

- Automatic execution of READ tools.
- Logging and notifications for WRITE tools.
- Explicit approval for DELETE_SEND tools.
- Blocks dangerous actions without approval.
- Unit tests using pytest.

## Project Structure

```text
Task_1_Risk_Levels/
├── README.md
├── main.py
├── tools/
├── security/
├── executor/
├── tests/
└── reports/
```

## Installation

Install pytest:

```bash
pip install pytest
```

## Run Application

```bash
python main.py
```

## Run Tests

```bash
python -m pytest -v
```

## Concepts

- Risk Classification
- Least Privilege
- Policy Enforcement
- Explicit Approval
