"""
Sample Test Cases for Research Automation Agent
================================================
Predefined test cases covering common AI agent tasks.
"""

from eval_framework import TestCase
from typing import Any, Dict


# ============================================================
# Research & Monitoring Tasks
# ============================================================

RESEARCH_TASKS = [
    TestCase(
        name="twitter_search_ai_news",
        input={
            "task": "search",
            "platform": "twitter",
            "keywords": ["AI", "LLM", "agents"],
            "limit": 10
        },
        expected=lambda x: isinstance(x, dict) and "results" in x,
        metadata={"category": "research", "priority": "high"}
    ),
    TestCase(
        name="linkedin_search_automation",
        input={
            "task": "search",
            "platform": "linkedin",
            "keywords": ["automation", "AI"],
            "limit": 5
        },
        expected=lambda x: isinstance(x, dict) and "results" in x,
        metadata={"category": "research", "priority": "medium"}
    ),
    TestCase(
        name="web_search_latest_papers",
        input={
            "task": "search",
            "platform": "web",
            "query": "transformer architecture 2025",
            "limit": 10
        },
        expected=lambda x: isinstance(x, dict) and len(x.get("results", [])) > 0,
        metadata={"category": "research", "priority": "high"}
    ),
]

# ============================================================
# Content Processing Tasks
# ============================================================

CONTENT_TASKS = [
    TestCase(
        name="extract_tweet_entities",
        input={
            "task": "extract",
            "content": "Just read an amazing paper on #AI agents by @researcher! Check it out at https://example.com/paper",
            "extract": ["hashtags", "mentions", "urls"]
        },
        expected=lambda x: isinstance(x, dict) and "hashtags" in x,
        metadata={"category": "processing"}
    ),
    TestCase(
        name="categorize_content_technology",
        input={
            "task": "categorize",
            "content": "OpenAI releases GPT-5 with advanced reasoning capabilities",
            "categories": ["technology", "business", "science", "other"]
        },
        expected="technology",
        metadata={"category": "processing"}
    ),
    TestCase(
        name="sentiment_analysis_positive",
        input={
            "task": "sentiment",
            "content": "This is an incredible breakthrough in AI research!"
        },
        expected=lambda x: x in ["positive", "POSITIVE"],
        metadata={"category": "processing"}
    ),
]

# ============================================================
# Knowledge Base Tasks
# ============================================================

KNOWLEDGE_BASE_TASKS = [
    TestCase(
        name="save_to_knowledge_base",
        input={
            "task": "save",
            "content": "Important finding: Agents can now self-improve through reflection",
            "tags": ["agents", "self-improvement", "research"]
        },
        expected=lambda x: x.get("saved", False) == True,
        metadata={"category": "knowledge_base"}
    ),
    TestCase(
        name="search_knowledge_base",
        input={
            "task": "search",
            "query": "agents reflection",
            "limit": 5
        },
        expected=lambda x: isinstance(x, dict) and "results" in x,
        metadata={"category": "knowledge_base"}
    ),
    TestCase(
        name="update_knowledge_entry",
        input={
            "task": "update",
            "entry_id": "kb-123",
            "updates": {"tags": ["updated", "verified"]}
        },
        expected=lambda x: x.get("updated", False) == True,
        metadata={"category": "knowledge_base"}
    ),
]

# ============================================================
# Summary & Report Tasks
# ============================================================

SUMMARY_TASKS = [
    TestCase(
        name="daily_summary_generation",
        input={
            "task": "summarize",
            "type": "daily",
            "sources": ["twitter", "linkedin", "web"],
            "date": "2025-02-14"
        },
        expected=lambda x: isinstance(x, str) and len(x) > 50,
        metadata={"category": "reporting"}
    ),
    TestCase(
        name="topic_brief_generation",
        input={
            "task": "brief",
            "topic": "LLM Agents",
            "sections": ["definition", "use_cases", "trends"]
        },
        expected=lambda x: isinstance(x, dict) and len(x) >= 2,
        metadata={"category": "reporting"}
    ),
]

# ============================================================
# Error Handling Tests (should_fail=True)
# ============================================================

ERROR_HANDLING_TESTS = [
    TestCase(
        name="invalid_platform_handling",
        input={
            "task": "search",
            "platform": "invalid_platform",
            "keywords": ["test"]
        },
        expected=None,
        should_fail=True,
        metadata={"category": "error_handling"}
    ),
    TestCase(
        name="empty_query_handling",
        input={
            "task": "search",
            "query": ""
        },
        expected=None,
        should_fail=True,
        metadata={"category": "error_handling"}
    ),
]

# ============================================================
# Combined Test Suite
# ============================================================

ALL_TEST_CASES = (
    RESEARCH_TASKS +
    CONTENT_TASKS +
    KNOWLEDGE_BASE_TASKS +
    SUMMARY_TASKS +
    ERROR_HANDLING_TESTS
)

# Test suite by category
TEST_SUITES = {
    "research": RESEARCH_TASKS,
    "content": CONTENT_TASKS,
    "knowledge_base": KNOWLEDGE_BASE_TASKS,
    "summary": SUMMARY_TASKS,
    "error_handling": ERROR_HANDLING_TESTS,
    "all": ALL_TEST_CASES
}


def get_suite(name: str = "all") -> list:
    """Get a test suite by name."""
    return TEST_SUITES.get(name, ALL_TEST_CASES)
