"""Date-based rules for tender evaluation.

Handles:
- Certificate validity (expiry date vs submission date)
- Years of continuous operation
"""

from datetime import date
from typing import Optional
from app.rules.models import RuleResult


class CertificateValidityRule:
    """Check if a certificate is valid (not expired) on a reference date."""

    def evaluate(
        self,
        expiry_date: Optional[date],
        reference_date: Optional[date],
    ) -> RuleResult:
        """Evaluate certificate validity.

        Args:
            expiry_date: Certificate expiry date.
            reference_date: Date to check validity against (usually submission deadline).

        Returns:
            RuleResult with VALID/EXPIRED/CANNOT_DETERMINE verdict.
        """
        if expiry_date is None:
            return RuleResult(
                rule_id="certificate_validity",
                verdict="CANNOT_DETERMINE",
                confidence=1.0,
                explanation="Certificate expiry date could not be determined from submitted documents.",
                inputs_used={"expiry_date": None, "reference_date": str(reference_date)},
            )

        if reference_date is None:
            return RuleResult(
                rule_id="certificate_validity",
                verdict="CANNOT_DETERMINE",
                confidence=1.0,
                explanation="Reference date not provided.",
                inputs_used={"expiry_date": str(expiry_date), "reference_date": None},
            )

        if expiry_date >= reference_date:
            return RuleResult(
                rule_id="certificate_validity",
                verdict="VALID",
                confidence=1.0,
                explanation=(
                    f"Certificate is valid. Expires on {expiry_date.strftime('%d %B %Y')}, "
                    f"which is on or after the reference date {reference_date.strftime('%d %B %Y')}."
                ),
                inputs_used={
                    "expiry_date": str(expiry_date),
                    "reference_date": str(reference_date),
                },
                computation=f"{expiry_date} >= {reference_date} → VALID",
            )
        else:
            days_expired = (reference_date - expiry_date).days
            return RuleResult(
                rule_id="certificate_validity",
                verdict="EXPIRED",
                confidence=1.0,
                explanation=(
                    f"Certificate EXPIRED on {expiry_date.strftime('%d %B %Y')}, "
                    f"which is {days_expired} days before the reference date "
                    f"{reference_date.strftime('%d %B %Y')}."
                ),
                inputs_used={
                    "expiry_date": str(expiry_date),
                    "reference_date": str(reference_date),
                },
                computation=f"{expiry_date} < {reference_date} → EXPIRED (by {days_expired} days)",
            )


class YearsOfOperationRule:
    """Check if a company has been in operation for minimum required years."""

    def __init__(self, min_years: int):
        self.min_years = min_years

    def evaluate(
        self,
        incorporation_date: Optional[date],
        reference_date: Optional[date],
    ) -> RuleResult:
        """Evaluate years of continuous operation.

        Args:
            incorporation_date: Date the company was incorporated/established.
            reference_date: Date to calculate years from (usually submission deadline).

        Returns:
            RuleResult with PASS/FAIL/INSUFFICIENT_DATA verdict.
        """
        if incorporation_date is None:
            return RuleResult(
                rule_id="years_of_operation",
                verdict="INSUFFICIENT_DATA",
                confidence=1.0,
                explanation="Incorporation/establishment date could not be determined.",
                inputs_used={"incorporation_date": None},
            )

        if reference_date is None:
            reference_date = date.today()

        # Calculate years as a float for precision
        days = (reference_date - incorporation_date).days
        years = days / 365.25  # Account for leap years

        if years >= self.min_years:
            return RuleResult(
                rule_id="years_of_operation",
                verdict="PASS",
                confidence=1.0,
                explanation=(
                    f"Company has been in operation for {years:.1f} years "
                    f"(incorporated {incorporation_date.strftime('%d %B %Y')}). "
                    f"Meets minimum requirement of {self.min_years} years."
                ),
                inputs_used={
                    "incorporation_date": str(incorporation_date),
                    "reference_date": str(reference_date),
                    "min_years": self.min_years,
                },
                computation=f"({reference_date} - {incorporation_date}) = {days} days = {years:.2f} years >= {self.min_years}",
                computed_years=years,
            )
        else:
            shortfall = self.min_years - years
            return RuleResult(
                rule_id="years_of_operation",
                verdict="FAIL",
                confidence=1.0,
                explanation=(
                    f"Company has been in operation for only {years:.1f} years "
                    f"(incorporated {incorporation_date.strftime('%d %B %Y')}). "
                    f"Does not meet minimum requirement of {self.min_years} years. "
                    f"Shortfall: {shortfall:.1f} years."
                ),
                inputs_used={
                    "incorporation_date": str(incorporation_date),
                    "reference_date": str(reference_date),
                    "min_years": self.min_years,
                },
                computation=f"({reference_date} - {incorporation_date}) = {days} days = {years:.2f} years < {self.min_years}",
                computed_years=years,
            )
