"""Document Type Classification.

Classifies uploaded documents into categories:
- financial_statement
- gst_certificate
- iso_certificate
- experience_certificate
- company_profile
- pan_card
- solvency_certificate
- unknown

For the prototype, uses keyword-based scoring (zero-shot approach).
In production, would be fine-tuned DistilBERT.
"""

from dataclasses import dataclass, field
import re


@dataclass
class ClassificationResult:
    """Result of document classification."""

    doc_type: str
    confidence: float
    all_scores: dict = field(default_factory=dict)


# Keyword patterns for each document type (weighted)
_CLASSIFICATION_PATTERNS: dict[str, list[tuple[str, float]]] = {
    "financial_statement": [
        (r"profit\s*&?\s*loss|p\s*&\s*l\s*account", 3.0),
        (r"balance\s*sheet", 3.0),
        (r"audited\s*financial", 3.0),
        (r"revenue\s*from\s*operations", 2.5),
        (r"total\s*(income|expenses|assets|liabilities)", 2.0),
        (r"net\s*(profit|worth)", 2.0),
        (r"chartered\s*accountant", 2.0),
        (r"annual\s*turnover", 2.5),
        (r"(FY|financial\s*year)\s*\d{4}", 1.5),
        (r"UDIN", 1.5),
        (r"depreciation", 1.0),
        (r"share\s*capital|reserves", 1.0),
    ],
    "gst_certificate": [
        (r"GST\s*REG[\s-]*06", 5.0),
        (r"REGISTRATION\s*CERTIFICATE", 2.0),
        (r"GSTIN|registration\s*number.*\d{2}[A-Z]{5}\d{4}", 4.0),
        (r"goods\s*and\s*services\s*tax", 3.0),
        (r"constitution\s*of\s*business", 2.0),
        (r"date\s*of\s*liability", 2.0),
        (r"type\s*of\s*registration.*regular", 2.0),
        (r"principal\s*place\s*of\s*business", 1.5),
        (r"CGST|SGST", 1.5),
    ],
    "iso_certificate": [
        (r"ISO\s*9001", 5.0),
        (r"quality\s*management\s*system", 4.0),
        (r"certificate\s*of\s*(registration|compliance)", 3.0),
        (r"certification\s*body", 2.5),
        (r"accreditation", 2.0),
        (r"surveillance\s*audit", 2.0),
        (r"NABCB|bureau\s*veritas|TUV|DNV|SGS", 2.0),
        (r"valid\s*until|validity", 1.5),
        (r"scope.*construction|engineering|works", 1.5),
        (r"ISO\s*14001|OHSAS|ISO\s*45001", 1.0),
    ],
    "experience_certificate": [
        (r"work\s*completion\s*certificate", 5.0),
        (r"satisfactorily\s*completed", 3.0),
        (r"tendered\s*value", 3.0),
        (r"date\s*of\s*start|actual\s*completion", 3.0),
        (r"agreement\s*no", 2.5),
        (r"quality\s*rating", 2.0),
        (r"executive\s*engineer|superintending\s*engineer", 2.0),
        (r"name\s*of\s*work", 2.5),
        (r"final\s*bill\s*amount", 2.0),
        (r"stipulated\s*completion", 2.0),
        (r"issuing\s*authority", 1.5),
    ],
    "company_profile": [
        (r"company\s*profile", 4.0),
        (r"CIN.*[A-Z]\d{5}[A-Z]{2}\d{4}", 4.0),
        (r"date\s*of\s*incorporation", 3.0),
        (r"registered\s*office", 2.5),
        (r"key\s*personnel", 2.5),
        (r"managing\s*director|proprietor|designated\s*partner", 2.0),
        (r"equipment\s*owned", 1.5),
        (r"certifications", 1.5),
        (r"about\s*the\s*company", 2.0),
        (r"bank\s*details", 1.0),
    ],
}


def classify_document(text: str) -> ClassificationResult:
    """Classify a document based on its text content.

    Uses keyword-based scoring for the prototype.
    Each document type has weighted keyword patterns.
    The type with the highest score wins.

    Args:
        text: The extracted text content of the document.

    Returns:
        ClassificationResult with doc_type, confidence, and all_scores.
    """
    if not text or not text.strip():
        return ClassificationResult(
            doc_type="unknown",
            confidence=0.0,
            all_scores={k: 0.0 for k in _CLASSIFICATION_PATTERNS},
        )

    text_lower = text.lower()
    scores: dict[str, float] = {}

    for doc_type, patterns in _CLASSIFICATION_PATTERNS.items():
        score = 0.0
        for pattern, weight in patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                score += weight * min(len(matches), 3)  # Cap at 3 matches per pattern
        scores[doc_type] = score

    # Find the winner
    if not scores or max(scores.values()) == 0:
        return ClassificationResult(
            doc_type="unknown",
            confidence=0.0,
            all_scores=scores,
        )

    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]

    # Normalize confidence: map score to 0-1 range
    # A score of 15+ is very confident, 5-15 is medium, <5 is low
    total_score = sum(scores.values())
    if total_score > 0:
        confidence = min(best_score / (total_score + 5), 1.0)  # Softmax-like normalization
    else:
        confidence = 0.0

    # Boost confidence if score is high absolute
    if best_score >= 15:
        confidence = max(confidence, 0.85)
    elif best_score >= 8:
        confidence = max(confidence, 0.7)

    # If confidence is too low, mark as unknown
    if confidence < 0.4:
        return ClassificationResult(
            doc_type="unknown",
            confidence=confidence,
            all_scores=scores,
        )

    return ClassificationResult(
        doc_type=best_type,
        confidence=confidence,
        all_scores=scores,
    )
