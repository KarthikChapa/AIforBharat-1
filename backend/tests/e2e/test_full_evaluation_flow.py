"""End-to-end tests for the complete evaluation flow.

These tests simulate the full user journey:
1. Operator uploads a tender document
2. System extracts eligibility criteria
3. Operator confirms criteria
4. Bidder documents are uploaded
5. Evaluation is triggered
6. System produces verdicts for each bidder × criterion
7. Ambiguous cases are routed to review queue
8. Report is generated

These tests use the sample test documents and validate against expected output.
"""

import pytest
import json
from pathlib import Path


class TestFullEvaluationFlow:
    """End-to-end test of the complete evaluation pipeline."""

    def test_complete_flow_eligible_bidder(
        self, sample_tender_path: Path, bidder_1_dir: Path
    ):
        """Full flow for an eligible bidder should produce ELIGIBLE verdict."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )

        # Step 1: Extract criteria from tender
        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)
        assert len(criteria) >= 6

        # Step 2: Evaluate bidder against criteria
        bidder_docs = list(bidder_1_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Step 3: Verify overall verdict
        assert evaluation.overall_verdict == "ELIGIBLE"
        assert evaluation.overall_confidence >= 0.8

        # Step 4: Verify all criteria pass
        for verdict in evaluation.criterion_verdicts:
            assert verdict.verdict in ("ELIGIBLE", "PASS", "VALID", "VALID_FORMAT", "COMPLETE")

    def test_complete_flow_ineligible_bidder(
        self, sample_tender_path: Path, bidder_2_dir: Path
    ):
        """Full flow for an ineligible bidder should produce NOT_ELIGIBLE verdict."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )

        # Step 1: Extract criteria
        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)

        # Step 2: Evaluate bidder
        bidder_docs = list(bidder_2_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Step 3: Verify overall verdict
        assert evaluation.overall_verdict == "NOT_ELIGIBLE"

        # Step 4: Verify specific failures
        failing_criteria = [
            v for v in evaluation.criterion_verdicts
            if v.verdict in ("NOT_ELIGIBLE", "FAIL", "EXPIRED", "MISSING", "INCOMPLETE")
        ]
        assert len(failing_criteria) >= 3

    def test_complete_flow_ambiguous_bidder(
        self, sample_tender_path: Path, bidder_3_dir: Path
    ):
        """Full flow for ambiguous bidder should produce NEEDS_MANUAL_REVIEW."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )

        # Step 1: Extract criteria
        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)

        # Step 2: Evaluate bidder
        bidder_docs = list(bidder_3_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Step 3: Verify overall verdict
        assert evaluation.overall_verdict == "NEEDS_MANUAL_REVIEW"

        # Step 4: Verify at least one criterion needs review
        review_items = [
            v for v in evaluation.criterion_verdicts
            if v.verdict == "NEEDS_MANUAL_REVIEW"
        ]
        assert len(review_items) >= 1

    def test_evaluation_matches_expected_output(self, test_documents_dir: Path):
        """Evaluation results should match the expected output JSON."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )

        # Load expected output
        expected_path = test_documents_dir / "expected_output" / "evaluation_results.json"
        expected = json.loads(expected_path.read_text())

        # Run evaluation for bidder 1
        tender_text = (test_documents_dir / "tender" / "sample_tender_construction.md").read_text()
        criteria = extract_criteria(tender_text)

        bidder_1_docs = list(
            (test_documents_dir / "bidders" / "bidder_1_eligible").glob("*.md")
        )
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_1_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Verify overall verdict matches expected
        expected_bidder_1 = expected["bidder_evaluations"][0]
        assert evaluation.overall_verdict == expected_bidder_1["overall_verdict"]

    def test_audit_trail_generated(
        self, sample_tender_path: Path, bidder_1_dir: Path
    ):
        """Full evaluation should generate a complete audit trail."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )

        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)

        bidder_docs = list(bidder_1_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Verify audit trail exists
        assert evaluation.audit_trail is not None
        assert len(evaluation.audit_trail) > 0

        # Each audit entry should have timestamp, action, and details
        for entry in evaluation.audit_trail:
            assert entry.timestamp is not None
            assert entry.action is not None
            assert entry.details is not None


class TestReportGeneration:
    """Test report generation from evaluation results."""

    def test_generate_evaluation_report(
        self, sample_tender_path: Path, bidder_1_dir: Path
    ):
        """Should generate a structured evaluation report."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )
        from app.services.report_service import generate_report

        # Run evaluation
        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)
        bidder_docs = list(bidder_1_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        # Generate report
        report = generate_report(
            tender_name="Construction of Multi-Storey Residential Quarters",
            evaluations=[evaluation],
        )

        assert report is not None
        assert report.summary is not None
        assert len(report.bidder_sections) == 1
        assert report.bidder_sections[0].bidder_name.lower() == "rajendra construction private limited"

    def test_report_includes_all_verdicts(
        self, sample_tender_path: Path, bidder_1_dir: Path
    ):
        """Report should include verdict for every criterion."""
        from app.services.evaluation_service import (
            extract_criteria,
            evaluate_bidder_from_documents,
        )
        from app.services.report_service import generate_report

        tender_text = sample_tender_path.read_text()
        criteria = extract_criteria(tender_text)
        bidder_docs = list(bidder_1_dir.glob("*.md"))
        evaluation = evaluate_bidder_from_documents(
            documents=bidder_docs,
            criteria=criteria,
            submission_date="2025-04-15",
        )

        report = generate_report(
            tender_name="Test Tender",
            evaluations=[evaluation],
        )

        # Each criterion should appear in the report
        section = report.bidder_sections[0]
        assert len(section.criterion_results) == len(criteria)
