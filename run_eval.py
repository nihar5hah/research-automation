#!/usr/bin/env python3
"""
Nightly Agent Evaluation Runner
===============================
Script to run agent evaluations on a schedule (via cron).

Usage:
    python run_eval.py                    # Run all tests
    python run_eval.py --suite research   # Run specific suite
    python run_eval.py --output report.json  # Save JSON report
    python run_eval.py --notify           # Send notification on completion

Cron Setup (run every night at 2 AM):
    0 2 * * * cd /home/hyper/.openclaw/workspace/research-automation && python run_eval.py --output eval_reports/$(date +\%Y-\%m-\%d).json

Environment Variables:
    AGENT_EXECUTOR: Module path to custom agent executor (e.g., "my_module.my_agent")
    COST_PER_TOKEN: Cost per token for cost tracking (default: 0.0001)
    LOG_FILE: Path to log file for test results
    NOTIFY_WEBHOOK: URL to send completion notification
"""

import argparse
import json
import os
import sys
import importlib
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from eval_framework import AgentEvaluator, TestCase
from test_cases import get_suite, TEST_SUITES


# Default agent executor - replace with actual implementation
def default_agent_executor(task: dict) -> dict:
    """Default executor - returns simulated response for testing."""
    import time
    time.sleep(0.05)  # Simulate latency
    
    task_type = task.get("task", "unknown")
    
    return {
        "output": {
            "results": [
                {"id": 1, "content": "Sample result 1", "score": 0.95},
                {"id": 2, "content": "Sample result 2", "score": 0.85}
            ]
        },
        "tokens_used": 100,
        "latency_ms": 50
    }


def load_agent_executor(module_path: str):
    """Load custom agent executor from module path."""
    try:
        module_name, func_name = module_path.rsplit(".", 1)
        module = importlib.import_module(module_name)
        return getattr(module, func_name)
    except Exception as e:
        print(f"Warning: Could not load custom executor {module_path}: {e}")
        print("Using default executor.")
        return default_agent_executor


def send_notification(webhook_url: str, report: dict):
    """Send notification webhook on completion."""
    if not webhook_url:
        return
    
    try:
        import urllib.request
        
        payload = json.dumps({
            "text": f"🤖 Agent Evaluation Complete",
            "blocks": [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{report['evaluator']}* - {report['timestamp']}"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Passed:*\n{report['passed']}/{report['total']}"},
                        {"type": "mrkdwn", "text": f"*Pass Rate:*\n{report['pass_rate']}"},
                        {"type": "mrkdwn", "text": f"*Cost:*\n${report['total_cost']:.4f}"},
                        {"type": "mrkdwn", "text": f"*Duration:*\n{report['avg_duration_ms']:.1f}ms avg"}
                    ]
                }
            ]
        }).encode()
        
        req = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=10)
        print("Notification sent successfully.")
    except Exception as e:
        print(f"Warning: Could not send notification: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Run nightly agent evaluations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        "--suite", "-s",
        choices=list(TEST_SUITES.keys()),
        default="all",
        help="Test suite to run (default: all)"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output file for JSON report (default: stdout)"
    )
    
    parser.add_argument(
        "--notify",
        action="store_true",
        help="Send notification on completion (requires NOTIFY_WEBHOOK env var)"
    )
    
    parser.add_argument(
        "--cost",
        type=float,
        default=0.0001,
        help="Cost per token (default: 0.0001)"
    )
    
    parser.add_argument(
        "--executor",
        help="Custom agent executor module.path (e.g., my_agent.execute)"
    )
    
    parser.add_argument(
        "--name",
        default="nightly-eval",
        help="Evaluator name (default: nightly-eval)"
    )
    
    args = parser.parse_args()
    
    # Load executor
    if args.executor:
        executor = load_agent_executor(args.executor)
    else:
        # Try to load from environment
        executor_path = os.environ.get("AGENT_EXECUTOR")
        if executor_path:
            executor = load_agent_executor(executor_path)
        else:
            executor = default_agent_executor
    
    # Get cost from environment or argument
    cost = float(os.environ.get("COST_PER_TOKEN", args.cost))
    
    # Get log file from environment
    log_file = os.environ.get("LOG_FILE")
    
    # Get webhook from environment
    webhook_url = os.environ.get("NOTIFY_WEBHOOK")
    
    print(f"\n{'='*60}")
    print(f"Starting Agent Evaluation: {args.name}")
    print(f"Suite: {args.suite}")
    print(f"Time: {datetime.utcnow().isoformat()}")
    print(f"{'='*60}\n")
    
    # Create evaluator
    evaluator = AgentEvaluator(
        name=args.name,
        agent_executor=executor,
        cost_per_token=cost,
        log_file=log_file
    )
    
    # Get test cases
    test_cases = get_suite(args.suite)
    print(f"Running {len(test_cases)} test cases...\n")
    
    # Run tests
    evaluator.run_suite(test_cases)
    
    # Generate report
    report = evaluator.report()
    
    # Print to console
    evaluator.print_report()
    
    # Save to file if requested
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"Report saved to: {output_path}")
    
    # Send notification if requested
    if args.notify and webhook_url:
        send_notification(webhook_url, report)
    
    # Exit with appropriate code
    sys.exit(0 if report["failed"] == 0 else 1)


if __name__ == "__main__":
    main()
