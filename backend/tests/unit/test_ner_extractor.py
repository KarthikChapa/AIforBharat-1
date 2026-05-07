"""Tests for Named Entity Recognition (NER) Extractor.

The NER extractor identifies and extracts structured entities from document text:
- MONEY: Monetary values in Indian formats (₹, Rs, Crore, Lakh)
- DATE: Dates in various Indian formats
- ORG: Organization names
- GSTIN: GST Identification Numbers
- PAN: Permanent Account Numbers
- CERT_NO: Certificate/registration numbers
- PERCENTAGE: Percentage values
"""

import pytest
from datetime import date


class TestMoneyExtraction:
    """Test extraction of monetary values from text."""

    def test_extract_rupee_with_indian_commas(self):
        """Should extract ₹9,85,45,000 as a money entity."""
        from app.ml.ner_extractor import extract_entities

        text = "Revenue from Operations was ₹9,85,45,000 for FY 2023-24."
        entities = extract_entities(text)
        money_entities = [e for e in entities if e.type == "MONEY"]
        assert len(money_entities) >= 1
        assert money_entities[0].value == 98545000

    def test_extract_crore_notation(self):
        """Should extract '4.85 Crore' as money."""
        from app.ml.ner_extractor import extract_entities

        text = "Tendered Value: Rs 4,85,00,000/- (Four Crore Eighty-Five Lakhs)"
        entities = extract_entities(text)
        money_entities = [e for e in entities if e.type == "MONEY"]
        assert any(e.value == 48500000 for e in money_entities)

    def test_extract_multiple_money_values(self):
        """Should extract all money values from a financial table."""
        from app.ml.ner_extractor import extract_entities

        text = """
        FY 2023-24: ₹9,85,45,000
        FY 2022-23: ₹8,72,30,000
        FY 2021-22: ₹7,45,60,000
        """
        entities = extract_entities(text)
        money_entities = [e for e in entities if e.type == "MONEY"]
        assert len(money_entities) == 3

    def test_extract_money_with_lakhs_context(self):
        """Should handle '(₹ in Lakhs)' table context."""
        from app.ml.ner_extractor import extract_entities

        text = "Revenue from Operations | 985.45 | (₹ in Lakhs)"
        entities = extract_entities(text, context_unit="lakhs")
        money_entities = [e for e in entities if e.type == "MONEY"]
        assert any(e.value == 98545000 for e in money_entities)


class TestDateExtraction:
    """Test extraction of dates from text."""

    def test_extract_indian_format_date(self):
        """Should extract '15th March 2025' as a date."""
        from app.ml.ner_extractor import extract_entities

        text = "Date of Issue: 15th March 2025"
        entities = extract_entities(text)
        date_entities = [e for e in entities if e.type == "DATE"]
        assert len(date_entities) >= 1
        assert date_entities[0].value == date(2025, 3, 15)

    def test_extract_slash_format_date(self):
        """Should extract '01/07/2017' as a date."""
        from app.ml.ner_extractor import extract_entities

        text = "Date of Liability: 01/07/2017"
        entities = extract_entities(text)
        date_entities = [e for e in entities if e.type == "DATE"]
        assert any(e.value == date(2017, 7, 1) for e in date_entities)

    def test_extract_expiry_date(self):
        """Should extract certificate validity dates."""
        from app.ml.ner_extractor import extract_entities

        text = "Valid Until: 9th December 2026"
        entities = extract_entities(text)
        date_entities = [e for e in entities if e.type == "DATE"]
        assert any(e.value == date(2026, 12, 9) for e in date_entities)


class TestGSTINExtraction:
    """Test extraction of GSTIN from text."""

    def test_extract_gstin(self):
        """Should extract valid GSTIN pattern."""
        from app.ml.ner_extractor import extract_entities

        text = "Registration Number: 29AABCR4567K1Z5"
        entities = extract_entities(text)
        gstin_entities = [e for e in entities if e.type == "GSTIN"]
        assert len(gstin_entities) == 1
        assert gstin_entities[0].value == "29AABCR4567K1Z5"

    def test_extract_gstin_from_dense_text(self):
        """Should find GSTIN even in dense paragraph text."""
        from app.ml.ner_extractor import extract_entities

        text = (
            "The company with GSTIN 29ABCPG5678R1Z3 is registered "
            "under the GST Act and has been filing returns regularly."
        )
        entities = extract_entities(text)
        gstin_entities = [e for e in entities if e.type == "GSTIN"]
        assert len(gstin_entities) == 1
        assert gstin_entities[0].value == "29ABCPG5678R1Z3"

    def test_no_false_positive_gstin(self):
        """Should not extract random alphanumeric strings as GSTIN."""
        from app.ml.ner_extractor import extract_entities

        text = "Reference No: CPWD/BLR-III/WCC/2023/156"
        entities = extract_entities(text)
        gstin_entities = [e for e in entities if e.type == "GSTIN"]
        assert len(gstin_entities) == 0


class TestOrganizationExtraction:
    """Test extraction of organization names."""

    def test_extract_company_name_with_prefix(self):
        """Should extract 'M/s Rajendra Construction Private Limited'."""
        from app.ml.ner_extractor import extract_entities

        text = "This is to certify that M/s Rajendra Construction Private Limited has completed the work."
        entities = extract_entities(text)
        org_entities = [e for e in entities if e.type == "ORG"]
        assert any("Rajendra Construction" in e.value for e in org_entities)

    def test_extract_government_department(self):
        """Should extract government department names."""
        from app.ml.ner_extractor import extract_entities

        text = "Issuing Authority: Executive Engineer, CPWD Division-III, Bengaluru"
        entities = extract_entities(text)
        org_entities = [e for e in entities if e.type == "ORG"]
        assert any("CPWD" in e.value for e in org_entities)


class TestCertificateNumberExtraction:
    """Test extraction of certificate/registration numbers."""

    def test_extract_cin(self):
        """Should extract CIN (Corporate Identification Number)."""
        from app.ml.ner_extractor import extract_entities

        text = "CIN: U45200KA2012PTC065432"
        entities = extract_entities(text)
        cert_entities = [e for e in entities if e.type == "CERT_NO"]
        assert any("U45200KA2012PTC065432" in e.value for e in cert_entities)

    def test_extract_iso_certificate_number(self):
        """Should extract ISO certificate number."""
        from app.ml.ner_extractor import extract_entities

        text = "Certificate No.: QMS/IND/2023/BLR-4521"
        entities = extract_entities(text)
        cert_entities = [e for e in entities if e.type == "CERT_NO"]
        assert any("QMS/IND/2023/BLR-4521" in e.value for e in cert_entities)


class TestEntityPositionTracking:
    """Test that extracted entities include position information for traceability."""

    def test_entities_have_span_info(self):
        """Each entity should include start/end character positions."""
        from app.ml.ner_extractor import extract_entities

        text = "Turnover was ₹5,00,00,000 in FY 2023-24."
        entities = extract_entities(text)
        for entity in entities:
            assert hasattr(entity, "start")
            assert hasattr(entity, "end")
            assert entity.start >= 0
            assert entity.end > entity.start
            assert entity.end <= len(text)

    def test_entities_have_source_text(self):
        """Each entity should include the original text span."""
        from app.ml.ner_extractor import extract_entities

        text = "Registration Number: 29AABCR4567K1Z5"
        entities = extract_entities(text)
        gstin_entities = [e for e in entities if e.type == "GSTIN"]
        assert gstin_entities[0].source_text == "29AABCR4567K1Z5"
