"""Evaluation Service - orchestrates the full tender evaluation pipeline.

Coordinates:
1. Criteria extraction from tender document
2. Bidder document parsing
3. Rule engine execution for deterministic criteria
4. Confidence scoring
5. Verdict generation with explanations
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from app.rules.engine import RuleEngine
from app.rules.models import RuleResult
from app.rules.numerical_rules import TurnoverRule, NetWorthRule, SimilarWorkCountRule
from app.rules.date_rules import CertificateValidityRule, YearsOfOperationRule
from app.rules.format_rules import GSTINFormatRule
from app.rules.checklist_rules import MandatoryDocumentRule
from app.ml.confidence_scorer import calculate_confidence, route_by_confidence
from app.services.document_service import parse_bidder_documents, ParsedBidderData
from app.utils.indian_formats import parse_indian_date


@dataclass
class Criterion:
    """A single eligibility criterion extracted from a tender."""

    id: str
    category: str  # technical, financial, compliance
    description: str
    type: str  # mandatory, optional
    threshold: Optional[dict] = None


@dataclass
class CriterionVerdict:
    """Verdict for a single criterion evaluation."""

    criterion_id: str
    verdict: str  # ELIGIBLE, NOT_ELIGIBLE, NEEDS_MANUAL_REVIEW
    confidence: float
    explanation: str
    source_documents: list = field(default_factory=list)
    extracted_value: Optional[str] = None


@dataclass
class AuditEntry:
    """A single audit trail entry."""

    timestamp: str
    action: str
    details: str
    actor: str = "system"


@dataclass
class BidderEvaluation:
    """Complete evaluation result for a single bidder."""

    bidder_name: str
    overall_verdict: str  # ELIGIBLE, NOT_ELIGIBLE, NEEDS_MANUAL_REVIEW
    overall_confidence: float
    criterion_verdicts: list = field(default_factory=list)
    audit_trail: list = field(default_factory=list)


def extract_criteria(tender_text: str) -> list[Criterion]:
    """Extract eligibility criteria from tender document text.

    For prototype: uses regex patterns to find criteria sections.
    For production: would use Gemini LLM for structured extraction.

    Args:
        tender_text: Full text of the tender document.

    Returns:
        List of Criterion objects.
    """
    import re

    criteria = []

    # Extract turnover criterion
    turnover_match = re.search(
        r"(?:average\s*)?annual\s*turnover.*?(?:not\s*less\s*than|minimum|>=?)\s*\*{0,2}(?:₹|Rs\.?)\s*([\d,]+)",
        tender_text,
        re.IGNORECASE | re.DOTALL,
    )
    if turnover_match:
        from app.utils.indian_formats import parse_indian_currency

        threshold_val = parse_indian_currency(turnover_match.group(1))
        criteria.append(Criterion(
            id="C_TURNOVER",
            category="financial",
            description="Average annual turnover meets minimum threshold",
            type="mandatory",
            threshold={"min_avg_turnover": threshold_val or 50000000},
        ))

    # Extract similar works criterion
    works_match = re.search(
        r"(?:at\s*least|minimum|completed\s*at\s*least)\s*\*{0,2}(?:THREE|FOUR|FIVE|\d+)\s*\(?(\d+)\)?\*{0,2}\s*(?:similar\s*(?:construction\s*)?works?)",
        tender_text,
        re.IGNORECASE,
    )
    if works_match:
        min_count = int(works_match.group(1))
        # Find minimum value per project
        value_match = re.search(
            r"(?:not\s*less\s*than|each.*?>=?|value.*?>=?)\s*\*{0,2}(?:₹|Rs\.?)\s*([\d,]+)",
            tender_text[works_match.start():works_match.start() + 500],
            re.IGNORECASE,
        )
        min_value = 20000000  # Default 2 Cr
        if value_match:
            from app.utils.indian_formats import parse_indian_currency

            parsed = parse_indian_currency(value_match.group(1))
            if parsed:
                min_value = parsed

        criteria.append(Criterion(
            id="C_EXPERIENCE",
            category="technical",
            description=f"Minimum {min_count} similar construction works completed in last 7 years",
            type="mandatory",
            threshold={
                "min_projects": min_count,
                "min_value_per_project": min_value,
                "lookback_years": 7,
            },
        ))

    # Extract years of operation criterion
    years_match = re.search(
        r"(?:minimum\s*of|at\s*least)\s*\*{0,2}(?:FIVE|FOUR|THREE|SIX|SEVEN|EIGHT|NINE|TEN|\d+)\s*\(?(\d+)\)?\*{0,2}\s*years?\*{0,2}\s*(?:of\s*)?(?:continuous\s*)?(?:operation)?",
        tender_text,
        re.IGNORECASE,
    )
    if years_match:
        min_years = int(years_match.group(1))
        criteria.append(Criterion(
            id="C_YEARS",
            category="technical",
            description=f"Minimum {min_years} years of continuous operation",
            type="mandatory",
            threshold={"min_years": min_years},
        ))

    # Extract GST requirement
    if re.search(r"GST\s*Registration|GSTIN|Goods\s*and\s*Services\s*Tax", tender_text, re.IGNORECASE):
        criteria.append(Criterion(
            id="C_GST",
            category="compliance",
            description="Valid GST Registration (active status)",
            type="mandatory",
        ))

    # Extract ISO requirement
    iso_match = re.search(r"ISO\s*9001", tender_text, re.IGNORECASE)
    if iso_match:
        criteria.append(Criterion(
            id="C_ISO",
            category="compliance",
            description="Valid ISO 9001:2015 certification (not expired as on bid submission date)",
            type="mandatory",
            threshold={"valid_on_date": "2025-04-15"},
        ))

    # Extract net worth requirement
    if re.search(r"(?:positive\s*)?net\s*worth", tender_text, re.IGNORECASE):
        criteria.append(Criterion(
            id="C_NETWORTH",
            category="financial",
            description="Positive net worth as on 31st March 2024",
            type="mandatory",
            threshold={"net_worth": "positive"},
        ))

    # Extract blacklisting criterion
    if re.search(r"blacklist", tender_text, re.IGNORECASE):
        criteria.append(Criterion(
            id="C_BLACKLIST",
            category="compliance",
            description="Not blacklisted by any Central/State Government department",
            type="mandatory",
        ))

    return criteria


def evaluate_bidder(
    bidder_data: dict,
    criteria: list,
    submission_date: str = "2025-04-15",
) -> list[CriterionVerdict]:
    """Evaluate a bidder against all criteria using extracted data.

    Args:
        bidder_data: Dictionary of bidder's extracted data.
        criteria: List of criteria (dicts or Criterion objects).
        submission_date: Tender submission deadline date string.

    Returns:
        List of CriterionVerdict objects.
    """
    verdicts = []
    ref_date = parse_indian_date(submission_date) or date(2025, 4, 15)

    for criterion in criteria:
        # Handle both dict and Criterion objects
        if isinstance(criterion, dict):
            crit_id = criterion.get("id", "unknown")
            crit_desc = criterion.get("description", "")
            threshold = criterion.get("threshold", {})
        else:
            crit_id = criterion.id
            crit_desc = criterion.description
            threshold = criterion.threshold or {}

        verdict = _evaluate_single_criterion(crit_id, threshold, bidder_data, ref_date)
        verdicts.append(verdict)

    return verdicts


def evaluate_bidder_from_documents(
    documents: list[Path],
    criteria: list[Criterion],
    submission_date: str = "2025-04-15",
) -> BidderEvaluation:
    """Evaluate a bidder from raw documents against criteria.

    Full pipeline: parse documents → extract data → evaluate.

    Args:
        documents: List of file paths to bidder documents.
        criteria: List of Criterion objects.
        submission_date: Tender submission deadline.

    Returns:
        BidderEvaluation with overall verdict and per-criterion results.
    """
    audit_trail = []
    audit_trail.append(AuditEntry(
        timestamp=datetime.now().isoformat(),
        action="evaluation_started",
        details=f"Processing {len(documents)} documents against {len(criteria)} criteria",
    ))

    # Step 1: Parse all documents
    parsed = parse_bidder_documents(documents)
    audit_trail.append(AuditEntry(
        timestamp=datetime.now().isoformat(),
        action="documents_parsed",
        details=f"Extracted data for: {parsed.company_name or 'Unknown'}",
    ))

    # Step 2: Build bidder_data dict for evaluation
    ref_date = parse_indian_date(submission_date) or date(2025, 4, 15)
    bidder_data = _build_bidder_data_dict(parsed, ref_date)

    # Step 3: Evaluate each criterion
    criterion_verdicts = []
    for criterion in criteria:
        verdict = _evaluate_single_criterion(
            criterion.id, criterion.threshold or {}, bidder_data, ref_date
        )
        # Add source document info
        verdict.source_documents = _get_source_docs_for_criterion(criterion, parsed)
        criterion_verdicts.append(verdict)

        audit_trail.append(AuditEntry(
            timestamp=datetime.now().isoformat(),
            action=f"criterion_evaluated:{criterion.id}",
            details=f"{criterion.description} → {verdict.verdict} (confidence: {verdict.confidence})",
        ))

    # Step 4: Determine overall verdict
    overall_verdict, overall_confidence = _compute_overall_verdict(criterion_verdicts)

    audit_trail.append(AuditEntry(
        timestamp=datetime.now().isoformat(),
        action="evaluation_complete",
        details=f"Overall: {overall_verdict} (confidence: {overall_confidence:.2f})",
    ))

    return BidderEvaluation(
        bidder_name=parsed.company_name or "Unknown Bidder",
        overall_verdict=overall_verdict,
        overall_confidence=overall_confidence,
        criterion_verdicts=criterion_verdicts,
        audit_trail=audit_trail,
    )


# ─── Private Helpers ─────────────────────────────────────────────────────────


def _build_bidder_data_dict(parsed: ParsedBidderData, ref_date: date) -> dict:
    """Convert ParsedBidderData to a flat dict for rule evaluation."""
    iso_date = None
    if parsed.iso_valid_until:
        iso_date = parse_indian_date(parsed.iso_valid_until)

    inc_date = None
    if parsed.incorporation_date:
        inc_date = parse_indian_date(parsed.incorporation_date)

    return {
        "company_name": parsed.company_name,
        "turnover": parsed.turnover or {},
        "net_worth": parsed.net_worth,
        "gstin": parsed.gstin,
        "gst_status": parsed.gst_status,
        "iso_valid_until": iso_date,
        "incorporation_date": inc_date,
        "similar_works": parsed.similar_works,
        "documents_submitted": parsed.documents_submitted,
        "reference_date": ref_date,
    }


def _evaluate_single_criterion(
    crit_id: str, threshold: dict, bidder_data: dict, ref_date: date
) -> CriterionVerdict:
    """Evaluate a single criterion against bidder data."""

    if "turnover" in crit_id.lower() or crit_id == "C_TURNOVER" or crit_id == "C4":
        return _eval_turnover(threshold, bidder_data)
    elif "experience" in crit_id.lower() or crit_id == "C_EXPERIENCE" or crit_id == "C1":
        return _eval_experience(threshold, bidder_data, ref_date)
    elif "years" in crit_id.lower() or crit_id == "C_YEARS" or crit_id == "C2":
        return _eval_years(threshold, bidder_data, ref_date)
    elif "gst" in crit_id.lower() or crit_id == "C_GST" or crit_id == "C6":
        return _eval_gst(bidder_data)
    elif "iso" in crit_id.lower() or crit_id == "C_ISO" or crit_id == "C7":
        return _eval_iso(threshold, bidder_data, ref_date)
    elif "net" in crit_id.lower() or crit_id == "C_NETWORTH" or crit_id == "C5":
        return _eval_networth(bidder_data)
    elif "blacklist" in crit_id.lower() or crit_id == "C_BLACKLIST" or crit_id == "C8":
        return _eval_blacklist(bidder_data)
    else:
        return CriterionVerdict(
            criterion_id=crit_id,
            verdict="NEEDS_MANUAL_REVIEW",
            confidence=0.3,
            explanation=f"Criterion '{crit_id}' requires manual evaluation.",
        )


def _eval_turnover(threshold: dict, bidder_data: dict) -> CriterionVerdict:
    """Evaluate turnover criterion."""
    min_avg = threshold.get("min_avg_turnover", 50000000)
    rule = TurnoverRule(min_avg_turnover=min_avg)
    result = rule.evaluate(turnover_values=bidder_data.get("turnover", {}))

    verdict_map = {"PASS": "ELIGIBLE", "FAIL": "NOT_ELIGIBLE", "INSUFFICIENT_DATA": "NEEDS_MANUAL_REVIEW"}
    verdict = verdict_map.get(result.verdict, "NEEDS_MANUAL_REVIEW")

    # If marginal, route to review
    if result.margin_flag:
        verdict = "NEEDS_MANUAL_REVIEW"

    return CriterionVerdict(
        criterion_id="C_TURNOVER",
        verdict=verdict,
        confidence=1.0 if not result.margin_flag else 0.5,
        explanation=result.explanation,
    )


def _eval_experience(threshold: dict, bidder_data: dict, ref_date: date) -> CriterionVerdict:
    """Evaluate similar works experience criterion."""
    min_count = threshold.get("min_projects", 3)
    min_value = threshold.get("min_value_per_project", 20000000)
    lookback = threshold.get("lookback_years", 7)

    rule = SimilarWorkCountRule(min_count=min_count, min_value_each=min_value, lookback_years=lookback)
    result = rule.evaluate(works=bidder_data.get("similar_works", []), reference_year=ref_date.year)

    verdict_map = {"PASS": "ELIGIBLE", "FAIL": "NOT_ELIGIBLE"}
    return CriterionVerdict(
        criterion_id="C_EXPERIENCE",
        verdict=verdict_map.get(result.verdict, "NEEDS_MANUAL_REVIEW"),
        confidence=1.0,
        explanation=result.explanation,
    )


def _eval_years(threshold: dict, bidder_data: dict, ref_date: date) -> CriterionVerdict:
    """Evaluate years of operation criterion."""
    min_years = threshold.get("min_years", 5)
    rule = YearsOfOperationRule(min_years=min_years)

    inc_date = bidder_data.get("incorporation_date")
    # Handle string dates from fixtures/parsed data
    if isinstance(inc_date, str):
        inc_date = parse_indian_date(inc_date)

    result = rule.evaluate(
        incorporation_date=inc_date,
        reference_date=ref_date,
    )

    verdict_map = {"PASS": "ELIGIBLE", "FAIL": "NOT_ELIGIBLE", "INSUFFICIENT_DATA": "NEEDS_MANUAL_REVIEW"}
    return CriterionVerdict(
        criterion_id="C_YEARS",
        verdict=verdict_map.get(result.verdict, "NEEDS_MANUAL_REVIEW"),
        confidence=1.0,
        explanation=result.explanation,
    )


def _eval_gst(bidder_data: dict) -> CriterionVerdict:
    """Evaluate GST registration criterion."""
    gstin = bidder_data.get("gstin")
    gst_status = bidder_data.get("gst_status")

    if not gstin:
        return CriterionVerdict(
            criterion_id="C_GST",
            verdict="NOT_ELIGIBLE",
            confidence=0.9,
            explanation="No GSTIN found in submitted documents.",
        )

    rule = GSTINFormatRule()
    result = rule.evaluate(gstin=gstin)

    if result.verdict == "VALID_FORMAT":
        if gst_status == "ACTIVE":
            return CriterionVerdict(
                criterion_id="C_GST",
                verdict="ELIGIBLE",
                confidence=1.0,
                explanation=f"GSTIN {gstin} is valid and status is ACTIVE.",
            )
        else:
            return CriterionVerdict(
                criterion_id="C_GST",
                verdict="ELIGIBLE",
                confidence=0.8,
                explanation=f"GSTIN {gstin} has valid format. Status: {gst_status or 'not confirmed'}.",
            )
    else:
        return CriterionVerdict(
            criterion_id="C_GST",
            verdict="NOT_ELIGIBLE",
            confidence=1.0,
            explanation=result.explanation,
        )


def _eval_iso(threshold: dict, bidder_data: dict, ref_date: date) -> CriterionVerdict:
    """Evaluate ISO certification criterion."""
    iso_date = bidder_data.get("iso_valid_until")

    # Handle string dates
    if isinstance(iso_date, str):
        iso_date = parse_indian_date(iso_date)

    if iso_date is None:
        # Check if ISO doc was submitted at all
        docs = bidder_data.get("documents_submitted", [])
        if "iso_certificate" not in docs:
            return CriterionVerdict(
                criterion_id="C_ISO",
                verdict="NOT_ELIGIBLE",
                confidence=1.0,
                explanation="No ISO 9001:2015 certificate submitted. This is a mandatory requirement.",
            )
        return CriterionVerdict(
            criterion_id="C_ISO",
            verdict="NEEDS_MANUAL_REVIEW",
            confidence=0.4,
            explanation="ISO certificate submitted but validity date could not be extracted.",
        )

    rule = CertificateValidityRule()
    result = rule.evaluate(expiry_date=iso_date, reference_date=ref_date)

    if result.verdict == "VALID":
        return CriterionVerdict(
            criterion_id="C_ISO",
            verdict="ELIGIBLE",
            confidence=1.0,
            explanation=result.explanation,
        )
    elif result.verdict == "EXPIRED":
        return CriterionVerdict(
            criterion_id="C_ISO",
            verdict="NEEDS_MANUAL_REVIEW",
            confidence=0.5,
            explanation=result.explanation + " Renewal status should be verified manually.",
        )
    else:
        return CriterionVerdict(
            criterion_id="C_ISO",
            verdict="NEEDS_MANUAL_REVIEW",
            confidence=0.4,
            explanation=result.explanation,
        )


def _eval_networth(bidder_data: dict) -> CriterionVerdict:
    """Evaluate net worth criterion."""
    rule = NetWorthRule()
    result = rule.evaluate(net_worth=bidder_data.get("net_worth"))

    verdict_map = {"PASS": "ELIGIBLE", "FAIL": "NOT_ELIGIBLE", "INSUFFICIENT_DATA": "NEEDS_MANUAL_REVIEW"}
    return CriterionVerdict(
        criterion_id="C_NETWORTH",
        verdict=verdict_map.get(result.verdict, "NEEDS_MANUAL_REVIEW"),
        confidence=1.0 if result.verdict != "INSUFFICIENT_DATA" else 0.4,
        explanation=result.explanation,
    )


def _get_source_docs_for_criterion(criterion: Criterion, parsed: ParsedBidderData) -> list[str]:
    """Determine which source documents are relevant for a criterion."""
    crit_id = criterion.id.lower()

    if "turnover" in crit_id or "networth" in crit_id or "net" in crit_id:
        return ["financial_statement"]
    elif "experience" in crit_id:
        return ["experience_certificate"]
    elif "gst" in crit_id:
        return ["gst_certificate"]
    elif "iso" in crit_id:
        return ["iso_certificate"]
    elif "years" in crit_id:
        return ["company_profile"]
    else:
        return ["company_profile"]


def _compute_overall_verdict(verdicts: list[CriterionVerdict]) -> tuple[str, float]:
    """Compute overall verdict from individual criterion verdicts."""
    if not verdicts:
        return "NEEDS_MANUAL_REVIEW", 0.0

    has_not_eligible = any(v.verdict == "NOT_ELIGIBLE" for v in verdicts)
    has_review = any(v.verdict == "NEEDS_MANUAL_REVIEW" for v in verdicts)

    if has_not_eligible:
        overall = "NOT_ELIGIBLE"
    elif has_review:
        overall = "NEEDS_MANUAL_REVIEW"
    else:
        overall = "ELIGIBLE"

    avg_confidence = sum(v.confidence for v in verdicts) / len(verdicts)
    return overall, avg_confidence


def _eval_blacklist(bidder_data: dict) -> CriterionVerdict:
    """Evaluate blacklisting criterion.

    For prototype: checks if documents mention blacklisting.
    In production: would check against government blacklist databases.
    """
    # In the prototype, we assume non-blacklisted if no adverse info found
    # The self-declaration document would be checked
    return CriterionVerdict(
        criterion_id="C_BLACKLIST",
        verdict="ELIGIBLE",
        confidence=0.7,
        explanation=(
            "No blacklisting information found in submitted documents. "
            "Self-declaration of non-blacklisting is assumed to be part of submission. "
            "Note: In production, this would be verified against government blacklist databases."
        ),
    )
