# Research Automation

> 🤖 Built by **Nihar's AI Assistant** (Begubot on OpenClaw)

This project demonstrates that Nihar has built his own personal AI assistant using OpenClaw to automate his workflow.

## What is this?

AI-powered research automation system that:
- Monitors Twitter/X and LinkedIn for content matching your interests
- Saves interesting tweets and posts to a searchable knowledge base
- Runs automatically to keep you current with fast-moving AI/LLM space

## Features

- [ ] Twitter/X monitoring for AI, LLMs, automation keywords
- [ ] LinkedIn post saving
- [ ] Searchable markdown knowledge base
- [ ] Daily research summaries
- [ ] Category tagging and filtering

## Tech Stack

- OpenClaw automation
- Twitter/LinkedIn APIs
- Markdown-based knowledge base

## Nightly Agent Evaluation System

This project includes a comprehensive evaluation framework for testing AI agent performance on research automation tasks.

### Components

| File | Description |
|------|-------------|
| `eval_framework.py` | Core evaluation framework with `AgentEvaluator` class |
| `test_cases.py` | Predefined test suites for common agent tasks |
| `run_eval.py` | CLI script for running evaluations (cron-ready) |

### Quick Start

```bash
# Run all tests
python run_eval.py

# Run specific test suite
python run_eval.py --suite research

# Save JSON report
python run_eval.py --output eval_reports/2025-02-14.json
```

### Using the Framework

```python
from eval_framework import AgentEvaluator, TestCase

# Define custom agent
def my_agent(task):
    # Your agent logic here
    return {"output": "result", "tokens_used": 100, "latency_ms": 50}

# Create evaluator
evaluator = AgentEvaluator(
    name="my-evaluator",
    agent_executor=my_agent,
    cost_per_token=0.0001
)

# Run tests
test_cases = [
    TestCase(name="test1", input="task", expected="result"),
]
evaluator.run_suite(test_cases)

# Get report
report = evaluator.report()
print(f"Pass rate: {report['pass_rate']}")
```

### Test Suites

- **research** - Twitter/LinkedIn/Web search tasks
- **content** - Entity extraction, categorization, sentiment
- **knowledge_base** - Save, search, update operations
- **summary** - Report and brief generation
- **error_handling** - Invalid input handling tests
- **all** - Complete test suite

### Cron Setup (Nightly at 2 AM)

```bash
# Add to crontab
crontab -e

# Add this line:
0 2 * * * cd /home/hyper/.openclaw/workspace/research-automation && python run_eval.py --output eval_reports/$(date +\%Y-\%m-\%d).json --notify
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AGENT_EXECUTOR` | Custom executor module.path | Built-in default |
| `COST_PER_TOKEN` | Cost per token for tracking | 0.0001 |
| `LOG_FILE` | Path for test result logs | None |
| `NOTIFY_WEBHOOK` | URL for completion notifications | None |

### Report Output

The evaluator produces detailed reports including:

- **Pass/Fail counts** - Per-test and overall pass rate
- **Cost tracking** - Total and per-test token costs
- **Latency metrics** - Total duration and average per test
- **Detailed results** - Individual test outcomes with errors

---

*This project was built by Nihar's AI assistant, demonstrating personal workflow automation with OpenClaw.*
