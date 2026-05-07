"""Confidence Scoring for evaluation verdicts.

Assigns a calibrated probability (0.0 to 1.0) indicating how confident
the system is in its verdict. This drives routing:
- >= 0.6: AUTO_DECIDE (system makes the call)
- < 0.6: NEEDS_MANUAL_REVIEW (routed to human)

Factors:
- source: Where the verdict came from (rule_engine > ner_model > ocr > llm)
- extraction_quality: How clean was the text extraction (0-1)
- document_quality: How readable was the source document (0-1)
- match_type: How strong is the evidence match (exact > partial > inferred)
"""


# Source reliability weights
_SOURCE_WEIGHTS = {
    "rule_engine": 1.0,  # Rules are deterministic, always max confidence
    "ner_model": 0.9,
    "ocr": 0.65,
    "llm": 0.75,
}

# Match type weights
_MATCH_WEIGHTS = {
    "exact": 1.0,
    "partial": 0.7,
    "inferred": 0.5,
}

# Confidence threshold for auto-decision
CONFIDENCE_THRESHOLD = 0.6


def calculate_confidence(
    source: str,
    extraction_quality: float,
    document_quality: float,
    match_type: str,
) -> float:
    """Calculate confidence score for a verdict.

    Args:
        source: Origin of the verdict ('rule_engine', 'ner_model', 'ocr', 'llm').
        extraction_quality: Quality of text extraction (0.0 to 1.0).
        document_quality: Quality of source document (0.0 to 1.0).
        match_type: Strength of evidence match ('exact', 'partial', 'inferred').

    Returns:
        Confidence score between 0.0 and 1.0.
    """
    # Rule engine always gets 1.0
    if source == "rule_engine":
        return 1.0

    # Get weights
    source_weight = _SOURCE_WEIGHTS.get(source, 0.5)
    match_weight = _MATCH_WEIGHTS.get(match_type, 0.5)

    # Clamp inputs to [0, 1]
    extraction_quality = max(0.0, min(1.0, extraction_quality))
    document_quality = max(0.0, min(1.0, document_quality))

    # Weighted combination
    # Formula: source_reliability * (0.25*extraction + 0.25*document + 0.5*match)
    quality_score = (
        0.25 * extraction_quality
        + 0.25 * document_quality
        + 0.5 * match_weight
    )

    confidence = source_weight * quality_score

    # Ensure bounds
    return max(0.0, min(1.0, confidence))


def route_by_confidence(confidence: float) -> str:
    """Determine routing based on confidence score.

    Args:
        confidence: The confidence score (0.0 to 1.0).

    Returns:
        'AUTO_DECIDE' if confidence >= threshold, 'NEEDS_MANUAL_REVIEW' otherwise.
    """
    if confidence >= CONFIDENCE_THRESHOLD:
        return "AUTO_DECIDE"
    else:
        return "NEEDS_MANUAL_REVIEW"
