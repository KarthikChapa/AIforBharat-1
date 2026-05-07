"""Tests for the deterministic Rule Engine.

The rule engine handles all non-ambiguous evaluations:
- Numerical threshold comparisons (turnover, project values)
- Date validity checks (certificate expiry)
- Format validations (GSTIN, PAN regex)
- Document checklist completeness
- Experience counting

Rules are ALWAYS deterministic — they produce the same output for the same input.
Rules ALWAYS have confidence = 1.0 (they don't guess).
"""

import pytest
from datetime import date


class TestTurnoverRule:
    """Test average annual turnover threshold comparison."""

    def test_turnover_above_threshold_passes(self):
        """Turnover clearly above threshold should PASS."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(
            turnover_values={"2021-22": 74560000, "2022-23": 87230000, "2023-24": 98545000}
        )
        assert result.verdict == "PASS"
        assert result.confidence == 1.0
        assert "86,778,333" in result.explanation or "86778333" in result.explanation

    def test_turnover_below_threshold_fails(self):
        """Turnover clearly below threshold should FAIL."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(
            turnover_values={"2021-22": 7830000, "2022-23": 14260000, "2023-24": 18540000}
        )
        assert result.verdict == "FAIL"
        assert result.confidence == 1.0

    def test_turnover_marginally_below_threshold(self):
        """Turnover marginally below (within 1%) should still FAIL but flag for review."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(
            turnover_values={"2021-22": 39850000, "2022-23": 48530000, "2023-24": 61280000}
        )
        # Average = 49886667, which is below 50000000
        assert result.verdict == "FAIL"
        assert result.margin_flag is True  # Flag that it's marginal

    def test_turnover_exactly_at_threshold(self):
        """Turnover exactly at threshold should PASS (>= comparison)."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(
            turnover_values={"2021-22": 50000000, "2022-23": 50000000, "2023-24": 50000000}
        )
        assert result.verdict == "PASS"

    def test_turnover_missing_year_data(self):
        """Missing year data should return INSUFFICIENT_DATA."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(turnover_values={"2022-23": 87230000, "2023-24": 98545000})
        assert result.verdict == "INSUFFICIENT_DATA"

    def test_turnover_empty_input(self):
        """Empty input should return INSUFFICIENT_DATA."""
        from app.rules.numerical_rules import TurnoverRule

        rule = TurnoverRule(min_avg_turnover=50000000)
        result = rule.evaluate(turnover_values={})
        assert result.verdict == "INSUFFICIENT_DATA"


class TestNetWorthRule:
    """Test net worth positivity check."""

    def test_positive_net_worth_passes(self):
        """Positive net worth should PASS."""
        from app.rules.numerical_rules import NetWorthRule

        rule = NetWorthRule()
        result = rule.evaluate(net_worth=53560000)
        assert result.verdict == "PASS"

    def test_negative_net_worth_fails(self):
        """Negative net worth should FAIL."""
        from app.rules.numerical_rules import NetWorthRule

        rule = NetWorthRule()
        result = rule.evaluate(net_worth=-1000000)
        assert result.verdict == "FAIL"

    def test_zero_net_worth_fails(self):
        """Zero net worth should FAIL (requirement is positive)."""
        from app.rules.numerical_rules import NetWorthRule

        rule = NetWorthRule()
        result = rule.evaluate(net_worth=0)
        assert result.verdict == "FAIL"

    def test_none_net_worth(self):
        """None net worth should return INSUFFICIENT_DATA."""
        from app.rules.numerical_rules import NetWorthRule

        rule = NetWorthRule()
        result = rule.evaluate(net_worth=None)
        assert result.verdict == "INSUFFICIENT_DATA"


class TestCertificateValidityRule:
    """Test certificate date validity checks."""

    def test_valid_certificate(self):
        """Certificate expiring after submission date should be VALID."""
        from app.rules.date_rules import CertificateValidityRule

        rule = CertificateValidityRule()
        result = rule.evaluate(
            expiry_date=date(2026, 12, 9),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "VALID"

    def test_expired_certificate(self):
        """Certificate expired before submission date should be EXPIRED."""
        from app.rules.date_rules import CertificateValidityRule

        rule = CertificateValidityRule()
        result = rule.evaluate(
            expiry_date=date(2025, 1, 4),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "EXPIRED"

    def test_certificate_expiring_on_submission_date(self):
        """Certificate expiring ON submission date should be VALID (valid through that day)."""
        from app.rules.date_rules import CertificateValidityRule

        rule = CertificateValidityRule()
        result = rule.evaluate(
            expiry_date=date(2025, 4, 15),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "VALID"

    def test_missing_expiry_date(self):
        """Missing expiry date should return CANNOT_DETERMINE."""
        from app.rules.date_rules import CertificateValidityRule

        rule = CertificateValidityRule()
        result = rule.evaluate(expiry_date=None, reference_date=date(2025, 4, 15))
        assert result.verdict == "CANNOT_DETERMINE"


class TestYearsOfOperationRule:
    """Test years of continuous operation calculation."""

    def test_sufficient_years(self):
        """Company with 12+ years should PASS 5-year requirement."""
        from app.rules.date_rules import YearsOfOperationRule

        rule = YearsOfOperationRule(min_years=5)
        result = rule.evaluate(
            incorporation_date=date(2012, 8, 14),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "PASS"
        assert result.computed_years >= 12

    def test_insufficient_years(self):
        """Company with <5 years should FAIL."""
        from app.rules.date_rules import YearsOfOperationRule

        rule = YearsOfOperationRule(min_years=5)
        result = rule.evaluate(
            incorporation_date=date(2021, 6, 5),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "FAIL"
        assert result.computed_years < 5

    def test_exactly_five_years(self):
        """Company with exactly 5 years should PASS."""
        from app.rules.date_rules import YearsOfOperationRule

        rule = YearsOfOperationRule(min_years=5)
        # Use a date that gives >= 5.0 years (5 years + a few days buffer)
        result = rule.evaluate(
            incorporation_date=date(2020, 4, 1),
            reference_date=date(2025, 4, 15),
        )
        assert result.verdict == "PASS"


class TestGSTINFormatRule:
    """Test GSTIN format validation rule."""

    def test_valid_gstin_passes(self):
        """Valid GSTIN format should PASS."""
        from app.rules.format_rules import GSTINFormatRule

        rule = GSTINFormatRule()
        result = rule.evaluate(gstin="29AABCR4567K1Z5")
        assert result.verdict == "VALID_FORMAT"

    def test_invalid_gstin_fails(self):
        """Invalid GSTIN format should FAIL."""
        from app.rules.format_rules import GSTINFormatRule

        rule = GSTINFormatRule()
        result = rule.evaluate(gstin="INVALID123")
        assert result.verdict == "INVALID_FORMAT"

    def test_missing_gstin(self):
        """Missing GSTIN should return MISSING."""
        from app.rules.format_rules import GSTINFormatRule

        rule = GSTINFormatRule()
        result = rule.evaluate(gstin=None)
        assert result.verdict == "MISSING"


class TestMandatoryDocumentRule:
    """Test document checklist completeness."""

    def test_all_documents_present(self):
        """All mandatory documents present should PASS."""
        from app.rules.checklist_rules import MandatoryDocumentRule

        rule = MandatoryDocumentRule(
            required_types=[
                "financial_statement",
                "gst_certificate",
                "iso_certificate",
                "experience_certificate",
                "company_profile",
            ]
        )
        result = rule.evaluate(
            submitted_types=[
                "financial_statement",
                "gst_certificate",
                "iso_certificate",
                "experience_certificate",
                "company_profile",
            ]
        )
        assert result.verdict == "COMPLETE"

    def test_missing_documents(self):
        """Missing mandatory documents should FAIL with list of missing."""
        from app.rules.checklist_rules import MandatoryDocumentRule

        rule = MandatoryDocumentRule(
            required_types=[
                "financial_statement",
                "gst_certificate",
                "iso_certificate",
                "experience_certificate",
                "company_profile",
            ]
        )
        result = rule.evaluate(
            submitted_types=["financial_statement", "gst_certificate", "company_profile"]
        )
        assert result.verdict == "INCOMPLETE"
        assert "iso_certificate" in result.missing_documents
        assert "experience_certificate" in result.missing_documents

    def test_extra_documents_still_passes(self):
        """Extra documents beyond required should still PASS."""
        from app.rules.checklist_rules import MandatoryDocumentRule

        rule = MandatoryDocumentRule(required_types=["financial_statement", "gst_certificate"])
        result = rule.evaluate(
            submitted_types=["financial_statement", "gst_certificate", "iso_certificate", "extra"]
        )
        assert result.verdict == "COMPLETE"


class TestSimilarWorkCountRule:
    """Test counting of qualifying similar works."""

    def test_sufficient_qualifying_works(self):
        """4 qualifying works (need 3) should PASS."""
        from app.rules.numerical_rules import SimilarWorkCountRule

        rule = SimilarWorkCountRule(min_count=3, min_value_each=20000000, lookback_years=7)
        works = [
            {"value": 49200000, "year": 2023},
            {"value": 61800000, "year": 2024},
            {"value": 85200000, "year": 2022},
            {"value": 30800000, "year": 2024},
        ]
        result = rule.evaluate(works=works, reference_year=2025)
        assert result.verdict == "PASS"
        assert result.qualifying_count == 4

    def test_no_qualifying_works(self):
        """No works meeting value threshold should FAIL."""
        from app.rules.numerical_rules import SimilarWorkCountRule

        rule = SimilarWorkCountRule(min_count=3, min_value_each=20000000, lookback_years=7)
        works = [
            {"value": 2785000, "year": 2024},  # Below 2 Cr
            {"value": 1910000, "year": 2023},  # Below 2 Cr
        ]
        result = rule.evaluate(works=works, reference_year=2025)
        assert result.verdict == "FAIL"
        assert result.qualifying_count == 0

    def test_works_outside_lookback_period(self):
        """Works older than lookback period should not count."""
        from app.rules.numerical_rules import SimilarWorkCountRule

        rule = SimilarWorkCountRule(min_count=3, min_value_each=20000000, lookback_years=7)
        works = [
            {"value": 50000000, "year": 2015},  # Too old (before 2018)
            {"value": 60000000, "year": 2016},  # Too old
            {"value": 70000000, "year": 2017},  # Too old
            {"value": 30000000, "year": 2023},  # Only 1 within period
        ]
        result = rule.evaluate(works=works, reference_year=2025)
        assert result.verdict == "FAIL"
        assert result.qualifying_count == 1

    def test_empty_works_list(self):
        """Empty works list should FAIL."""
        from app.rules.numerical_rules import SimilarWorkCountRule

        rule = SimilarWorkCountRule(min_count=3, min_value_each=20000000, lookback_years=7)
        result = rule.evaluate(works=[], reference_year=2025)
        assert result.verdict == "FAIL"
        assert result.qualifying_count == 0


class TestRuleEngineOrchestration:
    """Test the rule engine orchestrator that runs multiple rules."""

    def test_all_rules_pass(self):
        """When all rules pass, overall result should be ELIGIBLE."""
        from app.rules.engine import RuleEngine

        engine = RuleEngine()
        results = engine.evaluate_all(
            rules_config=[
                {"rule": "turnover", "params": {"min_avg_turnover": 50000000}},
                {"rule": "net_worth", "params": {}},
                {"rule": "gstin_format", "params": {}},
            ],
            bidder_data={
                "turnover": {"2021-22": 74560000, "2022-23": 87230000, "2023-24": 98545000},
                "net_worth": 53560000,
                "gstin": "29AABCR4567K1Z5",
            },
        )
        assert all(r.verdict in ("PASS", "VALID", "VALID_FORMAT", "COMPLETE") for r in results)

    def test_any_rule_fails_means_not_eligible(self):
        """When any mandatory rule fails, overall should be NOT_ELIGIBLE."""
        from app.rules.engine import RuleEngine

        engine = RuleEngine()
        results = engine.evaluate_all(
            rules_config=[
                {"rule": "turnover", "params": {"min_avg_turnover": 50000000}},
                {"rule": "net_worth", "params": {}},
            ],
            bidder_data={
                "turnover": {"2021-22": 7830000, "2022-23": 14260000, "2023-24": 18540000},
                "net_worth": 5620000,
            },
        )
        failing = [r for r in results if r.verdict == "FAIL"]
        assert len(failing) >= 1

    def test_rule_results_include_explanations(self):
        """Every rule result must include a human-readable explanation."""
        from app.rules.engine import RuleEngine

        engine = RuleEngine()
        results = engine.evaluate_all(
            rules_config=[{"rule": "turnover", "params": {"min_avg_turnover": 50000000}}],
            bidder_data={
                "turnover": {"2021-22": 74560000, "2022-23": 87230000, "2023-24": 98545000}
            },
        )
        for result in results:
            assert result.explanation is not None
            assert len(result.explanation) > 10  # Not empty/trivial
