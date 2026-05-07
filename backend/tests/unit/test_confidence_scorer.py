"""Tests for Confidence Scoring Model.

The confidence scorer assigns a calibrated probability (0.0 to 1.0) to each verdict,
indicating how confident the system is in its assessment. This drives the
ELIGIBLE / NOT_ELIGIBLE / NEEDS_MANUAL_REVIEW routing.

Confidence is based on:
- Extraction quality (was OCR clean? was text clearly structured?)
- Source document type (typed PDF > scanned > photo)
- Match strength (exact match > partial > inferred)
- Rule vs LLM (rules always get 1.0, LLM outputs get lower)
"""

import pytest


class TestConfidenceScorer:
    """Test confidence score calculation."""

    def test_high_confidence_for_rule_based_verdict(self):
        """Rule engine verdicts should always get confidence = 1.0."""
        from app.ml.confidence_scorer import calculate_confidence

        score = calculate_confidence(
            source="rule_engine",
            extraction_quality=0.95,
            document_quality=0.9,
            match_type="exact",
        )
        assert score == 1.0

    def test_high_confidence_for_clear_extraction(self):
        """Clear text extraction + exact match should give high confidence."""
        from app.ml.confidence_scorer import calculate_confidence

        score = calculate_confidence(
            source="ner_model",
            extraction_quality=0.95,
            document_quality=0.9,
            match_type="exact",
        )
        assert score >= 0.85

    def test_medium_confidence_for_partial_match(self):
        """Partial match with decent extraction should give medium confidence."""
        from app.ml.confidence_scorer import calculate_confidence

        score = calculate_confidence(
            source="ner_model",
            extraction_quality=0.7,
            document_quality=0.7,
            match_type="partial",
        )
        assert 0.5 <= score <= 0.85

    def test_low_confidence_for_poor_quality_scan(self):
        """Poor quality scanned document should give low confidence."""
        from app.ml.confidence_scorer import calculate_confidence

        score = calculate_confidence(
            source="ocr",
            extraction_quality=0.4,
            document_quality=0.3,
            match_type="inferred",
        )
        assert score < 0.5

    def test_low_confidence_for_llm_interpretation(self):
        """LLM-based interpretation should get lower confidence than rules."""
        from app.ml.confidence_scorer import calculate_confidence

        score = calculate_confidence(
            source="llm",
            extraction_quality=0.8,
            document_quality=0.9,
            match_type="inferred",
        )
        assert score < 0.9  # LLM never gets max confidence

    def test_confidence_threshold_routing(self):
        """Scores below threshold should route to NEEDS_MANUAL_REVIEW."""
        from app.ml.confidence_scorer import route_by_confidence

        assert route_by_confidence(0.9) == "AUTO_DECIDE"
        assert route_by_confidence(0.7) == "AUTO_DECIDE"
        assert route_by_confidence(0.5) == "NEEDS_MANUAL_REVIEW"
        assert route_by_confidence(0.3) == "NEEDS_MANUAL_REVIEW"

    def test_confidence_score_bounds(self):
        """Confidence should always be between 0.0 and 1.0."""
        from app.ml.confidence_scorer import calculate_confidence

        # Even with extreme inputs, should stay bounded
        score = calculate_confidence(
            source="rule_engine",
            extraction_quality=1.0,
            document_quality=1.0,
            match_type="exact",
        )
        assert 0.0 <= score <= 1.0

        score = calculate_confidence(
            source="ocr",
            extraction_quality=0.0,
            document_quality=0.0,
            match_type="inferred",
        )
        assert 0.0 <= score <= 1.0
