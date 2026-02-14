"""
Agent Evaluation Framework for Research Automation
===================================================
A lightweight testing framework for evaluating AI agent performance.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from datetime import datetime
import json
import time


@dataclass
class TestCase:
    """Represents a single test case for agent evaluation."""
    name: str
    input: Any
    expected: Any
    should_fail: bool = False
    timeout: int = 60
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestResult:
    """Represents the result of a single test run."""
    test_name: str
    passed: bool
    actual: Any
    expected: Any
    duration_ms: float
    cost: float = 0.0
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class AgentEvaluator:
    """
    Evaluates AI agent performance on defined test cases.
    
    Supports:
    - Cost and latency tracking
    - Configurable agent executors
    - Detailed reporting
    """
    
    def __init__(
        self,
        name: str = "agent-evaluator",
        agent_executor: Optional[Callable] = None,
        cost_per_token: float = 0.0,
        log_file: Optional[str] = None
    ):
        self.name = name
        self.agent_executor = agent_executor or self._default_executor
        self.cost_per_token = cost_per_token
        self.log_file = log_file
        self.results: List[TestResult] = []
    
    def _default_executor(self, input_text: Any) -> Dict[str, Any]:
        """Default executor that just echoes input for testing."""
        return {
            "output": str(input_text),
            "tokens_used": len(str(input_text).split()),
            "latency_ms": 0
        }
    
    def run_test(self, test_case: TestCase) -> TestResult:
        """Run a single test case and return the result."""
        start_time = time.time()
        
        try:
            # Execute the agent
            result = self.agent_executor(test_case.input)
            
            actual = result.get("output", result.get("result"))
            tokens_used = result.get("tokens_used", 0)
            cost = tokens_used * self.cost_per_token
            
            # Check if test should fail
            if test_case.should_fail:
                passed = False
                error = "Test was expected to fail but passed"
            else:
                # Compare actual vs expected
                passed = self._compare(actual, test_case.expected)
                error = None if passed else f"Expected {test_case.expected}, got {actual}"
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            passed = test_case.should_fail
            actual = None
            cost = 0.0
            error = str(e)
        
        duration_ms = (time.time() - start_time) * 1000
        
        test_result = TestResult(
            test_name=test_case.name,
            passed=passed,
            actual=actual,
            expected=test_case.expected,
            duration_ms=duration_ms,
            cost=cost,
            error=error
        )
        
        self.results.append(test_result)
        
        # Log to file if configured
        if self.log_file:
            self._log_result(test_result)
        
        return test_result
    
    def _compare(self, actual: Any, expected: Any) -> bool:
        """Compare actual vs expected result."""
        if callable(expected):
            return expected(actual)
        if isinstance(expected, str):
            return str(actual) == expected
        if isinstance(expected, dict):
            return actual == expected
        return actual == expected
    
    def _log_result(self, result: TestResult):
        """Log result to file."""
        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps({
                    "test_name": result.test_name,
                    "passed": result.passed,
                    "timestamp": result.timestamp
                }) + "\n")
        except Exception:
            pass
    
    def run_suite(self, test_cases: List[TestCase]) -> List[TestResult]:
        """Run multiple test cases and return all results."""
        results = []
        for tc in test_cases:
            result = self.run_test(tc)
            results.append(result)
        return results
    
    def report(self) -> Dict[str, Any]:
        """Generate a summary report of all test results."""
        if not self.results:
            return {"total": 0, "passed": 0, "failed": 0, "results": []}
        
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        total_cost = sum(r.cost for r in self.results)
        total_duration = sum(r.duration_ms for r in self.results)
        
        return {
            "evaluator": self.name,
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{(passed/total*100):.1f}%" if total > 0 else "N/A",
            "total_cost": round(total_cost, 4),
            "total_duration_ms": round(total_duration, 2),
            "avg_duration_ms": round(total_duration/total, 2) if total > 0 else 0,
            "timestamp": datetime.utcnow().isoformat(),
            "results": [
                {
                    "name": r.test_name,
                    "passed": r.passed,
                    "duration_ms": round(r.duration_ms, 2),
                    "cost": round(r.cost, 4),
                    "error": r.error
                }
                for r in self.results
            ]
        }
    
    def print_report(self):
        """Print a human-readable report."""
        report = self.report()
        
        print(f"\n{'='*60}")
        print(f"Agent Evaluation Report: {report['evaluator']}")
        print(f"{'='*60}")
        print(f"Total:   {report['total']}")
        print(f"Passed:  {report['passed']} ✅")
        print(f"Failed:  {report['failed']} ❌")
        print(f"Rate:    {report['pass_rate']}")
        print(f"Cost:    ${report['total_cost']:.4f}")
        print(f"Time:    {report['total_duration_ms']:.2f}ms total, {report['avg_duration_ms']}ms avg")
        print(f"{'='*60}")
        
        if report['failed'] > 0:
            print("\nFailed Tests:")
            for r in report['results']:
                if not r['passed']:
                    print(f"  - {r['name']}: {r['error']}")
        
        print()


# Example agent executor for testing
def example_research_agent(task: str) -> Dict[str, Any]:
    """Example agent that simulates research tasks."""
    # Simulate processing time
    time.sleep(0.1)
    
    # Simple keyword-based responses for demo
    task_lower = task.lower()
    
    if "search" in task_lower or "find" in task_lower:
        output = f"Found 5 relevant results for: {task}"
    elif "summarize" in task_lower:
        output = f"Summary: Key points about the topic from recent research."
    elif "analyze" in task_lower:
        output = f"Analysis complete: Trend shows positive growth in the area."
    else:
        output = f"Completed task: {task}"
    
    return {
        "output": output,
        "tokens_used": len(task.split()) * 10,
        "latency_ms": 100
    }


if __name__ == "__main__":
    # Quick demo
    evaluator = AgentEvaluator(
        name="demo-evaluator",
        agent_executor=example_research_agent,
        cost_per_token=0.0001
    )
    
    test_cases = [
        TestCase(
            name="search_task",
            input="Search for latest AI agents research",
            expected=lambda x: "Found" in x
        ),
        TestCase(
            name="summarize_task",
            input="Summarize the paper on transformers",
            expected=lambda x: "Summary" in x
        ),
        TestCase(
            name="analyze_task", 
            input="Analyze the trends in LLM usage",
            expected=lambda x: "Analysis" in x
        )
    ]
    
    evaluator.run_suite(test_cases)
    evaluator.print_report()
