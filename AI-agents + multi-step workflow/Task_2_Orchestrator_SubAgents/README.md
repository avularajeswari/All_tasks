# Task 2 – Orchestrator and Sub-Agents

## 1. Project Overview

This project demonstrates the Orchestrator and Sub-Agent design pattern using Python and Ollama (Llama 3.2).

The orchestrator receives a goal, creates an execution plan, and delegates tasks to three specialist agents.

The main goal is:

**Prepare an outreach brief for Acme Corporation.**

## 2. Architecture

The system contains four agents:

- **Orchestrator Agent:** Creates the execution plan and manages task delegation.
- **Research Agent:** Researches company information and business opportunities.
- **Draft Agent:** Creates a professional outreach brief and email.
- **Review Agent:** Reviews and improves the final outreach brief.

## 3. Technologies Used

- Python
- Ollama
- Llama 3.2
- JSON

## 4. Project Structure

```text
Task_2_Orchestrator_SubAgents/
│
├── orchestrator.py
└── README.md
```

## 5. Execution Plan

The orchestrator creates three subtasks:

| Step | Agent | Responsibility |
|---|---|---|
| 1 | Research Agent | Research company information |
| 2 | Draft Agent | Prepare outreach brief |
| 3 | Review Agent | Review and improve the brief |

## 6. Context Isolation

Each sub-agent receives only the information needed to complete its task.

- Research Agent receives the company name.
- Draft Agent receives research findings.
- Review Agent receives the draft.

The full conversation history is not shared with every agent.

## 7. Output

The workflow collects the outputs from all three agents and produces a final outreach brief.

The final brief contains:

- Company overview.
- Business opportunities.
- Outreach objective.
- Value proposition.
- Professional outreach email.
- Suggested next step.

## 8. When Multi-Agent Is Better Than a Single Agent

1. Multi-agent systems are better when a task requires multiple different skills, such as research, writing and reviewing.
2. Each specialist agent can focus on one responsibility, improving task organization and quality.
3. An orchestrator can divide complex tasks into smaller subtasks and delegate them efficiently.
4. Context isolation reduces unnecessary information sharing between agents and makes workflows easier to maintain.

## 9. How to Run

Install the Ollama Python package:

```bash
pip install ollama
```

Download the model:

```bash
ollama pull llama3.2
```

Run the project:

```bash
python orchestrator.py
```

## 10. Learning Outcomes

- Understanding the Orchestrator Pattern.
- Creating and executing multi-step plans.
- Delegating tasks to specialist agents.
- Implementing context isolation.
- Collecting outputs from multiple agents.
- Producing a final result through multi-agent collaboration.

---

**Project:** Task 2 – Orchestrator and Sub-Agents  
**Model:** Llama 3.2  
**Runtime:** Ollama  
**Language:** Python