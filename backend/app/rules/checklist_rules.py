"""Document checklist rules for tender evaluation.

Handles:
- Mandatory document completeness check
"""

from app.rules.models import RuleResult


class MandatoryDocumentRule:
    """Check that all mandatory documents have been submitted."""

    def __init__(self, required_types: list[str]):
        self.required_types = required_types

    def evaluate(self, submitted_types: list[str]) -> RuleResult:
        """Evaluate document checklist completeness.

        Args:
            submitted_types: List of document types that were submitted.

        Returns:
            RuleResult with COMPLETE/INCOMPLETE verdict.
        """
        submitted_set = set(submitted_types)
        required_set = set(self.required_types)

        missing = required_set - submitted_set
        extra = submitted_set - required_set

        if not missing:
            explanation = (
                f"All {len(self.required_types)} mandatory documents submitted. "
                f"Types: {', '.join(sorted(required_set))}."
            )
            if extra:
                explanation += f" Additional documents also submitted: {', '.join(sorted(extra))}."

            return RuleResult(
                rule_id="mandatory_documents",
                verdict="COMPLETE",
                confidence=1.0,
                explanation=explanation,
                inputs_used={
                    "required_types": self.required_types,
                    "submitted_types": submitted_types,
                },
                computation=f"required={sorted(required_set)}, submitted={sorted(submitted_set)}, missing=[]",
            )
        else:
            return RuleResult(
                rule_id="mandatory_documents",
                verdict="INCOMPLETE",
                confidence=1.0,
                explanation=(
                    f"Missing {len(missing)} mandatory document(s): {', '.join(sorted(missing))}. "
                    f"Submitted: {', '.join(sorted(submitted_set)) if submitted_set else 'none'}."
                ),
                inputs_used={
                    "required_types": self.required_types,
                    "submitted_types": submitted_types,
                },
                computation=f"required={sorted(required_set)}, submitted={sorted(submitted_set)}, missing={sorted(missing)}",
                missing_documents=sorted(missing),
            )
