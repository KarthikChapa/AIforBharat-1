"""Tests for Indian number and date format parsing utilities.

These tests verify that the system correctly handles Indian-specific formats:
- Currency in Lakhs/Crores notation
- Indian number system (commas at 2-digit intervals after first 3)
- Date formats commonly used in Indian documents
- GSTIN format validation
- PAN format validation
"""

import pytest
from datetime import date


class TestIndianCurrencyParsing:
    """Test parsing of Indian currency values from various text formats."""

    def test_parse_rupee_symbol_with_commas(self):
        """₹5,00,00,000 should parse to 50000000 (5 Crore)."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("₹5,00,00,000") == 50000000

    def test_parse_rs_prefix(self):
        """Rs. 5,00,00,000/- should parse to 50000000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("Rs. 5,00,00,000/-") == 50000000

    def test_parse_crore_text(self):
        """'5 Crore' or '5 Cr' should parse to 50000000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("5 Crore") == 50000000
        assert parse_indian_currency("5 Cr") == 50000000
        assert parse_indian_currency("5Cr") == 50000000

    def test_parse_lakh_text(self):
        """'50 Lakh' or '50 Lakhs' should parse to 5000000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("50 Lakh") == 5000000
        assert parse_indian_currency("50 Lakhs") == 5000000

    def test_parse_crore_and_lakh_combined(self):
        """'4 Crore 85 Lakhs' should parse to 48500000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("4 Crore 85 Lakhs") == 48500000

    def test_parse_decimal_crore(self):
        """'8.67 Crore' should parse to 86700000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("8.67 Crore") == 86700000

    def test_parse_words_rupees(self):
        """'Rupees Five Crore Only' should parse to 50000000."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("Rupees Five Crore Only") == 50000000

    def test_parse_plain_number(self):
        """Plain number '50000000' should parse correctly."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("50000000") == 50000000

    def test_parse_lakhs_in_table_format(self):
        """'985.45' in a table labeled '(₹ in Lakhs)' context should work."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("985.45", unit="lakhs") == 98545000

    def test_parse_returns_none_for_invalid(self):
        """Invalid input should return None, not raise."""
        from app.utils.indian_formats import parse_indian_currency

        assert parse_indian_currency("not a number") is None
        assert parse_indian_currency("") is None

    def test_parse_negative_value(self):
        """Negative values should be handled (e.g., losses)."""
        from app.utils.indian_formats import parse_indian_currency

        result = parse_indian_currency("-2.5 Crore")
        assert result == -25000000


class TestGSTINValidation:
    """Test GSTIN format validation."""

    def test_valid_gstin(self):
        """Valid GSTIN should pass validation."""
        from app.utils.indian_formats import validate_gstin

        assert validate_gstin("29AABCR4567K1Z5") is True
        assert validate_gstin("29ABCPG5678R1Z3") is True
        assert validate_gstin("29ABYFS9876L1Z8") is True

    def test_invalid_gstin_wrong_length(self):
        """GSTIN with wrong length should fail."""
        from app.utils.indian_formats import validate_gstin

        assert validate_gstin("29AABCR4567K1Z") is False  # 14 chars
        assert validate_gstin("29AABCR4567K1Z55") is False  # 16 chars

    def test_invalid_gstin_wrong_format(self):
        """GSTIN with invalid characters should fail."""
        from app.utils.indian_formats import validate_gstin

        assert validate_gstin("XXAABCR4567K1Z5") is False  # state code not numeric
        assert validate_gstin("29aabcr4567k1z5") is False  # lowercase

    def test_invalid_gstin_empty(self):
        """Empty or None GSTIN should fail."""
        from app.utils.indian_formats import validate_gstin

        assert validate_gstin("") is False
        assert validate_gstin(None) is False

    def test_extract_state_code_from_gstin(self):
        """Should extract state code (first 2 digits) from GSTIN."""
        from app.utils.indian_formats import extract_gstin_state_code

        assert extract_gstin_state_code("29AABCR4567K1Z5") == "29"  # Karnataka


class TestPANValidation:
    """Test PAN format validation."""

    def test_valid_pan(self):
        """Valid PAN should pass."""
        from app.utils.indian_formats import validate_pan

        assert validate_pan("AABCR4567K") is True
        assert validate_pan("ABCPG5678R") is True

    def test_invalid_pan(self):
        """Invalid PAN should fail."""
        from app.utils.indian_formats import validate_pan

        assert validate_pan("AABCR456K") is False  # too short
        assert validate_pan("1ABCR4567K") is False  # starts with number
        assert validate_pan("") is False


class TestIndianDateParsing:
    """Test parsing of dates in Indian formats."""

    def test_parse_dd_mm_yyyy(self):
        """'15/04/2025' should parse to date(2025, 4, 15)."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("15/04/2025") == date(2025, 4, 15)

    def test_parse_dd_month_yyyy(self):
        """'15th April 2025' should parse correctly."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("15th April 2025") == date(2025, 4, 15)

    def test_parse_dd_mon_yyyy(self):
        """'15-Apr-2025' should parse correctly."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("15-Apr-2025") == date(2025, 4, 15)

    def test_parse_month_dd_yyyy(self):
        """'April 15, 2025' should parse correctly."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("April 15, 2025") == date(2025, 4, 15)

    def test_parse_iso_format(self):
        """'2025-04-15' should parse correctly."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("2025-04-15") == date(2025, 4, 15)

    def test_parse_with_ordinal_suffixes(self):
        """'1st', '2nd', '3rd', '22nd' should all work."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("1st January 2025") == date(2025, 1, 1)
        assert parse_indian_date("22nd November 2017") == date(2017, 11, 22)

    def test_parse_returns_none_for_invalid(self):
        """Invalid date should return None."""
        from app.utils.indian_formats import parse_indian_date

        assert parse_indian_date("not a date") is None
        assert parse_indian_date("") is None
