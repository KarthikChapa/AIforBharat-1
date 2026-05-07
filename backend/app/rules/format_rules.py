"""Format validation rules for tender evaluation.

Handles:
- GSTIN format validation
- PAN format validation
"""

from typing import Optional
from app.rules.models import RuleResult
from app.utils.indian_formats import validate_gstin, validate_pan


class GSTINFormatRule:
    """Validate GSTIN format and active status."""

    def evaluate(self, gstin: Optional[str]) -> RuleResult:
        """Evaluate GSTIN format validity.

        Args:
            gstin: The GSTIN string to validate.

        Returns:
            RuleResult with VALID_FORMAT/INVALID_FORMAT/MISSING verdict.
        """
        if gstin is None or gstin.strip() == "":
            return RuleResult(
                rule_id="gstin_format",
                verdict="MISSING",
                confidence=1.0,
                explanation="GSTIN not provided in submitted documents.",
                inputs_used={"gstin": gstin},
            )

        gstin = gstin.strip()

        if validate_gstin(gstin):
            return RuleResult(
                rule_id="gstin_format",
                verdict="VALID_FORMAT",
                confidence=1.0,
                explanation=f"GSTIN {gstin} has valid format (state code: {gstin[:2]}).",
                inputs_used={"gstin": gstin},
                computation=f"Pattern match: {gstin} → valid",
            )
        else:
            return RuleResult(
                rule_id="gstin_format",
                verdict="INVALID_FORMAT",
                confidence=1.0,
                explanation=(
                    f"GSTIN '{gstin}' does not match the expected format "
                    f"(2-digit state code + 10-char PAN + entity code + Z + checksum)."
                ),
                inputs_used={"gstin": gstin},
                computation=f"Pattern match: {gstin} → invalid",
            )


class PANFormatRule:
    """Validate PAN format."""

    def evaluate(self, pan: Optional[str]) -> RuleResult:
        """Evaluate PAN format validity.

        Args:
            pan: The PAN string to validate.

        Returns:
            RuleResult with VALID_FORMAT/INVALID_FORMAT/MISSING verdict.
        """
        if pan is None or pan.strip() == "":
            return RuleResult(
                rule_id="pan_format",
                verdict="MISSING",
                confidence=1.0,
                explanation="PAN not provided in submitted documents.",
                inputs_used={"pan": pan},
            )

        pan = pan.strip()

        if validate_pan(pan):
            return RuleResult(
                rule_id="pan_format",
                verdict="VALID_FORMAT",
                confidence=1.0,
                explanation=f"PAN {pan} has valid format.",
                inputs_used={"pan": pan},
            )
        else:
            return RuleResult(
                rule_id="pan_format",
                verdict="INVALID_FORMAT",
                confidence=1.0,
                explanation=f"PAN '{pan}' does not match expected format (5 letters + 4 digits + 1 letter).",
                inputs_used={"pan": pan},
            )
