"""Data models for rule engine results."""

from dataclasses import dataclass, field


@dataclass
class RuleResult:
    """Result of a single rule evaluation."""

    rule_id: str
    verdict: str  # PASS, FAIL, VALID, EXPIRED, INSUFFICIENT_DATA, etc.
    confidence: float = 1.0  # Rules are always 100% confident
    explanation: str = ""
    inputs_used: dict = field(default_factory=dict)
    computation: str = ""
    margin_flag: bool = False  # True if result is within 5% of threshold
    missing_documents: list = field(default_factory=list)
    qualifying_count: int = 0
    computed_years: float = 0.0
