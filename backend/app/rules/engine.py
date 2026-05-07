"""Rule Engine - orchestrates deterministic rule execution.

Every rule:
- Is a pure function (same input → same output)
- Has confidence = 1.0 (rules don't guess)
- Produces a human-readable explanation
- Logs inputs and computation for audit trail
"""

from typing import Any

from app.rules.models import RuleResult
from app.rules.numerical_rules import TurnoverRule, NetWorthRule, SimilarWorkCountRule
from app.rules.date_rules import CertificateValidityRule, YearsOfOperationRule
from app.rules.format_rules import GSTINFormatRule
from app.rules.checklist_rules import MandatoryDocumentRule


# Registry of available rules
_RULE_REGISTRY = {
    "turnover": TurnoverRule,
    "net_worth": NetWorthRule,
    "similar_work_count": SimilarWorkCountRule,
    "certificate_validity": CertificateValidityRule,
    "years_of_operation": YearsOfOperationRule,
    "gstin_format": GSTINFormatRule,
    "mandatory_documents": MandatoryDocumentRule,
}


class RuleEngine:
    """Orchestrates execution of multiple rules against bidder data."""

    def evaluate_all(
        self,
        rules_config: list[dict],
        bidder_data: dict,
    ) -> list[RuleResult]:
        """Execute all configured rules against bidder data.

        Args:
            rules_config: List of rule configurations, each with 'rule' name and 'params'.
            bidder_data: Dictionary of bidder's extracted data.

        Returns:
            List of RuleResult objects, one per rule.
        """
        results = []
        for config in rules_config:
            rule_name = config["rule"]
            params = config.get("params", {})

            rule_class = _RULE_REGISTRY.get(rule_name)
            if rule_class is None:
                results.append(
                    RuleResult(
                        rule_id=rule_name,
                        verdict="ERROR",
                        explanation=f"Unknown rule: {rule_name}",
                    )
                )
                continue

            rule = rule_class(**params)
            result = self._execute_rule(rule, rule_name, bidder_data)
            results.append(result)

        return results

    def _execute_rule(self, rule: Any, rule_name: str, bidder_data: dict) -> RuleResult:
        """Execute a single rule with appropriate data extraction."""
        try:
            if rule_name == "turnover":
                return rule.evaluate(turnover_values=bidder_data.get("turnover", {}))
            elif rule_name == "net_worth":
                return rule.evaluate(net_worth=bidder_data.get("net_worth"))
            elif rule_name == "gstin_format":
                return rule.evaluate(gstin=bidder_data.get("gstin"))
            elif rule_name == "similar_work_count":
                return rule.evaluate(
                    works=bidder_data.get("similar_works", []),
                    reference_year=bidder_data.get("reference_year", 2025),
                )
            elif rule_name == "certificate_validity":
                return rule.evaluate(
                    expiry_date=bidder_data.get("expiry_date"),
                    reference_date=bidder_data.get("reference_date"),
                )
            elif rule_name == "years_of_operation":
                return rule.evaluate(
                    incorporation_date=bidder_data.get("incorporation_date"),
                    reference_date=bidder_data.get("reference_date"),
                )
            elif rule_name == "mandatory_documents":
                return rule.evaluate(
                    submitted_types=bidder_data.get("submitted_types", [])
                )
            else:
                return RuleResult(
                    rule_id=rule_name,
                    verdict="ERROR",
                    explanation=f"No handler for rule: {rule_name}",
                )
        except Exception as e:
            return RuleResult(
                rule_id=rule_name,
                verdict="ERROR",
                explanation=f"Rule execution failed: {str(e)}",
            )
