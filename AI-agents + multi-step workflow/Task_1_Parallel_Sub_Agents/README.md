# Task 1: Parallel Sub-Agents and Aggregation

## Objective
Execute three independent sub-agents in parallel and aggregate their outputs into one final summary.

## Agents
1. Company News Agent
2. Products Agent
3. Leadership Agent

## Technologies Used
- Python
- asyncio
- asyncio.gather()
- time
- JSON

## Features
- Parallel execution of three independent agents.
- Sequential and parallel execution time comparison.
- Failure handling using try/except.
- Final summary aggregation.
- Audit logging using JSONL.

## Execution
```bash
python parallel_agents.py
```

## Expected Output
- Sequential: approximately 9.1 seconds
- Parallel: approximately 3.2 seconds
- Summary produced with 3/3 sources.

## Failure Testing
Set FAIL_AGENT=products to simulate a failed agent.

The other agents continue executing, and the final summary mentions the missing information.

## Conclusion
Parallel execution reduces total execution time by running independent agents simultaneously while supporting failure handling and audit logging.
