"""Report Service - generates evaluation reports.

Produces structured reports from evaluation results:
- Summary table (all bidders × overall verdict)
- Per-bidder detailed breakdown
- Audit trail
- Exportable format (HTML/PDF)
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BidderReportSection:
    """Report section for a single bidder."""

    bidder_name: str
    overall_verdict: str
    overall_confidence: float
    criterion_results: list = field(default_factory=list)


@dataclass
class EvaluationReport:
    """Complete evaluation report."""

    tender_name: str
    summary: str
    bidder_sections: list = field(default_factory=list)
    audit_entries: list = field(default_factory=list)
    generated_at: Optional[str] = None


def generate_report(
    tender_name: str,
    evaluations: list,
) -> EvaluationReport:
    """Generate a structured evaluation report from evaluation results.

    Args:
        tender_name: Name of the tender being evaluated.
        evaluations: List of BidderEvaluation objects.

    Returns:
        EvaluationReport with summary and per-bidder sections.
    """
    from datetime import datetime

    bidder_sections = []
    for evaluation in evaluations:
        section = BidderReportSection(
            bidder_name=evaluation.bidder_name,
            overall_verdict=evaluation.overall_verdict,
            overall_confidence=evaluation.overall_confidence,
            criterion_results=evaluation.criterion_verdicts,
        )
        bidder_sections.append(section)

    # Generate summary
    total = len(evaluations)
    eligible = sum(1 for e in evaluations if e.overall_verdict == "ELIGIBLE")
    not_eligible = sum(1 for e in evaluations if e.overall_verdict == "NOT_ELIGIBLE")
    review = sum(1 for e in evaluations if e.overall_verdict == "NEEDS_MANUAL_REVIEW")

    summary = (
        f"Evaluation of {total} bidder(s) for '{tender_name}': "
        f"{eligible} eligible, {not_eligible} not eligible, {review} needs review."
    )

    # Collect audit entries
    audit_entries = []
    for evaluation in evaluations:
        if hasattr(evaluation, "audit_trail") and evaluation.audit_trail:
            audit_entries.extend(evaluation.audit_trail)

    return EvaluationReport(
        tender_name=tender_name,
        summary=summary,
        bidder_sections=bidder_sections,
        audit_entries=audit_entries,
        generated_at=datetime.now().isoformat(),
    )
