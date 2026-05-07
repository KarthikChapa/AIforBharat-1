"""Numerical threshold rules for tender evaluation.

Handles:
- Average annual turnover comparison
- Net worth positivity check
- Similar work count and value threshold
"""

from typing import Optional
from app.rules.models import RuleResult


class TurnoverRule:
    """Check if average annual turnover meets minimum threshold."""

    def __init__(self, min_avg_turnover: int):
        self.min_avg_turnover = min_avg_turnover

    def evaluate(self, turnover_values: dict) -> RuleResult:
        """Evaluate turnover against threshold.

        Args:
            turnover_values: Dict of {year: amount} e.g. {"2021-22": 74560000}

        Returns:
            RuleResult with PASS/FAIL/INSUFFICIENT_DATA verdict.
        """
        if not turnover_values or len(turnover_values) < 3:
            return RuleResult(
                rule_id="turnover",
                verdict="INSUFFICIENT_DATA",
                explanation=(
                    f"Need 3 years of turnover data, got {len(turnover_values) if turnover_values else 0}."
                ),
                inputs_used={"turnover_values": turnover_values},
            )

        values = list(turnover_values.values())
        average = sum(values) / len(values)

        # Check if within 5% margin (for flagging borderline cases)
        margin_threshold = self.min_avg_turnover * 0.95
        is_marginal = margin_threshold <= average < self.min_avg_turnover

        if average >= self.min_avg_turnover:
            verdict = "PASS"
            explanation = (
                f"Average annual turnover is ₹{int(average):,} "
                f"which meets the minimum requirement of ₹{self.min_avg_turnover:,}."
            )
        else:
            verdict = "FAIL"
            shortfall = self.min_avg_turnover - average
            explanation = (
                f"Average annual turnover is ₹{int(average):,} "
                f"which is below the minimum requirement of ₹{self.min_avg_turnover:,}. "
                f"Shortfall: ₹{int(shortfall):,}."
            )

        return RuleResult(
            rule_id="turnover",
            verdict=verdict,
            confidence=1.0,
            explanation=explanation,
            inputs_used={"turnover_values": turnover_values, "threshold": self.min_avg_turnover},
            computation=f"Average = ({' + '.join(str(v) for v in values)}) / {len(values)} = {int(average)}",
            margin_flag=is_marginal,
        )


class NetWorthRule:
    """Check if net worth is positive."""

    def evaluate(self, net_worth: Optional[int]) -> RuleResult:
        """Evaluate net worth positivity.

        Args:
            net_worth: Net worth value in rupees.

        Returns:
            RuleResult with PASS/FAIL/INSUFFICIENT_DATA verdict.
        """
        if net_worth is None:
            return RuleResult(
                rule_id="net_worth",
                verdict="INSUFFICIENT_DATA",
                explanation="Net worth value not provided or could not be extracted.",
                inputs_used={"net_worth": None},
            )

        if net_worth > 0:
            return RuleResult(
                rule_id="net_worth",
                verdict="PASS",
                confidence=1.0,
                explanation=f"Net worth is ₹{net_worth:,} (positive). Requirement met.",
                inputs_used={"net_worth": net_worth},
                computation=f"net_worth = {net_worth} > 0 → PASS",
            )
        else:
            return RuleResult(
                rule_id="net_worth",
                verdict="FAIL",
                confidence=1.0,
                explanation=f"Net worth is ₹{net_worth:,} (not positive). Requirement: positive net worth.",
                inputs_used={"net_worth": net_worth},
                computation=f"net_worth = {net_worth} <= 0 → FAIL",
            )


class SimilarWorkCountRule:
    """Count qualifying similar works within lookback period."""

    def __init__(self, min_count: int, min_value_each: int, lookback_years: int):
        self.min_count = min_count
        self.min_value_each = min_value_each
        self.lookback_years = lookback_years

    def evaluate(self, works: list, reference_year: int = 2025) -> RuleResult:
        """Evaluate number of qualifying similar works.

        Args:
            works: List of dicts with 'value' and 'year' keys.
            reference_year: Current year for lookback calculation.

        Returns:
            RuleResult with PASS/FAIL verdict and qualifying count.
        """
        if not works:
            return RuleResult(
                rule_id="similar_work_count",
                verdict="FAIL",
                confidence=1.0,
                explanation=(
                    f"No similar works submitted. "
                    f"Requirement: minimum {self.min_count} works, "
                    f"each ≥ ₹{self.min_value_each:,}, within last {self.lookback_years} years."
                ),
                inputs_used={"works": works},
                qualifying_count=0,
            )

        cutoff_year = reference_year - self.lookback_years
        qualifying = []
        non_qualifying = []

        for work in works:
            value = work.get("value", 0)
            year = work.get("year", 0)

            if year >= cutoff_year and value >= self.min_value_each:
                qualifying.append(work)
            else:
                reasons = []
                if year < cutoff_year:
                    reasons.append(f"year {year} is before cutoff {cutoff_year}")
                if value < self.min_value_each:
                    reasons.append(f"value ₹{value:,} below ₹{self.min_value_each:,}")
                non_qualifying.append({**work, "reasons": reasons})

        count = len(qualifying)
        verdict = "PASS" if count >= self.min_count else "FAIL"

        if verdict == "PASS":
            explanation = (
                f"{count} qualifying similar works found (requirement: {self.min_count}). "
                f"All are within last {self.lookback_years} years and ≥ ₹{self.min_value_each:,} each."
            )
        else:
            explanation = (
                f"Only {count} qualifying similar works found (requirement: {self.min_count}). "
                f"Each must be ≥ ₹{self.min_value_each:,} and within last {self.lookback_years} years."
            )

        return RuleResult(
            rule_id="similar_work_count",
            verdict=verdict,
            confidence=1.0,
            explanation=explanation,
            inputs_used={
                "works": works,
                "min_count": self.min_count,
                "min_value_each": self.min_value_each,
                "lookback_years": self.lookback_years,
                "reference_year": reference_year,
            },
            computation=f"qualifying = {count}, required = {self.min_count}",
            qualifying_count=count,
        )
