"""Tests for Document Type Classification.

The document classifier determines what type of document has been uploaded:
- financial_statement (balance sheet, P&L, auditor certificate)
- gst_certificate (Form GST REG-06)
- iso_certificate (ISO 9001:2015 or similar)
- experience_certificate (work completion certificate)
- company_profile (company registration, profile document)
- pan_card
- solvency_certificate
- unknown (cannot classify with confidence)
"""

import pytest


class TestDocumentClassifier:
    """Test document type classification from text content."""

    def test_classify_financial_statement(self):
        """Text containing P&L, turnover, balance sheet keywords → financial_statement."""
        from app.ml.document_classifier import classify_document

        text = """
        AUDITED FINANCIAL STATEMENT SUMMARY
        PROFIT & LOSS ACCOUNT
        Revenue from Operations: 985.45 Lakhs
        Total Income: 997.95 Lakhs
        Net Profit After Tax: 78.95 Lakhs
        BALANCE SHEET SUMMARY
        Total Assets: 976.30 Lakhs
        Certified by: M/s Sharma & Associates, Chartered Accountants
        """
        result = classify_document(text)
        assert result.doc_type == "financial_statement"
        assert result.confidence >= 0.7

    def test_classify_gst_certificate(self):
        """Text containing GST REG-06, GSTIN, registration number → gst_certificate."""
        from app.ml.document_classifier import classify_document

        text = """
        Government of India
        Form GST REG-06
        REGISTRATION CERTIFICATE
        Registration Number: 29AABCR4567K1Z5
        Legal Name: RAJENDRA CONSTRUCTION PRIVATE LIMITED
        Constitution of Business: Private Limited Company
        Type of Registration: Regular
        """
        result = classify_document(text)
        assert result.doc_type == "gst_certificate"
        assert result.confidence >= 0.8

    def test_classify_iso_certificate(self):
        """Text containing ISO 9001, Quality Management System → iso_certificate."""
        from app.ml.document_classifier import classify_document

        text = """
        CERTIFICATE OF REGISTRATION
        ISO 9001:2015
        Quality Management System
        This is to certify that M/s RAJENDRA CONSTRUCTION
        has been assessed and found to comply with the requirements of
        ISO 9001:2015
        Valid Until: 9th December 2026
        Certification Body: Bureau Veritas
        """
        result = classify_document(text)
        assert result.doc_type == "iso_certificate"
        assert result.confidence >= 0.8

    def test_classify_experience_certificate(self):
        """Text containing work completion, tendered value, date of start → experience_certificate."""
        from app.ml.document_classifier import classify_document

        text = """
        WORK COMPLETION CERTIFICATE
        Issuing Authority: Executive Engineer, CPWD Division-III
        Name of Work: Construction of G+4 Residential Quarters
        Tendered Value: Rs 4,85,00,000/-
        Date of Start: 15th March 2021
        Actual Completion: 28th August 2023
        Quality Rating: Satisfactory
        """
        result = classify_document(text)
        assert result.doc_type == "experience_certificate"
        assert result.confidence >= 0.7

    def test_classify_company_profile(self):
        """Text containing company information, CIN, incorporation → company_profile."""
        from app.ml.document_classifier import classify_document

        text = """
        COMPANY PROFILE
        Legal Name: Rajendra Construction Private Limited
        CIN: U45200KA2012PTC065432
        Date of Incorporation: 14th August 2012
        Type: Private Limited Company
        Key Personnel: Managing Director, Chief Engineer
        """
        result = classify_document(text)
        assert result.doc_type == "company_profile"
        assert result.confidence >= 0.7

    def test_classify_unknown_document(self):
        """Unrecognizable text should return 'unknown' with low confidence."""
        from app.ml.document_classifier import classify_document

        text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit."
        result = classify_document(text)
        assert result.doc_type == "unknown"
        assert result.confidence < 0.5

    def test_classify_empty_text(self):
        """Empty text should return 'unknown'."""
        from app.ml.document_classifier import classify_document

        result = classify_document("")
        assert result.doc_type == "unknown"

    def test_classify_returns_all_scores(self):
        """Classification should return scores for all categories (for transparency)."""
        from app.ml.document_classifier import classify_document

        text = "AUDITED FINANCIAL STATEMENT Revenue from Operations Total Assets"
        result = classify_document(text)
        assert hasattr(result, "all_scores")
        assert isinstance(result.all_scores, dict)
        assert "financial_statement" in result.all_scores
        assert "gst_certificate" in result.all_scores
