"""Indian number, currency, and date format parsing utilities.

Handles:
- Indian currency notation (₹, Rs, Crore, Lakh, Indian comma system)
- GSTIN validation and extraction
- PAN validation
- Indian date formats (DD/MM/YYYY, ordinal suffixes, month names)
"""

import re
from datetime import date
from typing import Optional

# ─── Currency Parsing ────────────────────────────────────────────────────────

# Word-to-number mapping for Indian English
_WORD_TO_NUM = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100,
}

_MULTIPLIERS = {
    "crore": 10000000,
    "crores": 10000000,
    "cr": 10000000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "thousand": 1000,
    "thousands": 1000,
}

# Month name mapping
_MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2,
    "march": 3, "mar": 3, "april": 4, "apr": 4,
    "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


def parse_indian_currency(text: str, unit: Optional[str] = None) -> Optional[int]:
    """Parse Indian currency value from text to integer (in rupees).

    Handles formats:
    - ₹5,00,00,000 or Rs. 5,00,00,000/-
    - 5 Crore, 5 Cr, 5Cr
    - 50 Lakh, 50 Lakhs
    - 4 Crore 85 Lakhs
    - 8.67 Crore
    - Rupees Five Crore Only
    - Plain numbers: 50000000
    - Table values with unit context: 985.45 (in Lakhs)

    Args:
        text: The text containing a currency value.
        unit: Optional context unit ('lakhs', 'crores') for table values.

    Returns:
        Integer value in rupees, or None if parsing fails.
    """
    if not text or not text.strip():
        return None

    text = text.strip()

    # Handle negative values
    is_negative = False
    if text.startswith("-") or text.startswith("("):
        is_negative = True
        text = text.lstrip("-").strip("()").strip()

    # Remove common prefixes/suffixes
    text = re.sub(r"^(₹|Rs\.?|INR|Rupees?)\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"/-$", "", text)
    text = re.sub(r"\s*(only|/-)\s*$", "", text, flags=re.IGNORECASE)

    result = _try_parse_with_multipliers(text)
    if result is None:
        result = _try_parse_word_format(text)
    if result is None:
        plain = _try_parse_plain_number(text)
        if plain is not None:
            result = int(plain) if plain == int(plain) else None

    # Apply unit context (for table values like "985.45" in Lakhs column)
    if result is None and unit:
        # If no result yet but we have a unit, try parsing as decimal with unit
        plain = _try_parse_plain_number(text)
        if plain is not None:
            unit_lower = unit.lower()
            if unit_lower in ("lakhs", "lakh", "lac", "lacs"):
                result = int(plain * 100000)
            elif unit_lower in ("crores", "crore", "cr"):
                result = int(plain * 10000000)
    elif result is not None and unit:
        unit_lower = unit.lower()
        if unit_lower in ("lakhs", "lakh", "lac", "lacs"):
            result = int(result * 100000)
        elif unit_lower in ("crores", "crore", "cr"):
            result = int(result * 10000000)

    if result is not None and is_negative:
        result = -result

    return result


def _try_parse_with_multipliers(text: str) -> Optional[int]:
    """Try parsing text that contains Crore/Lakh multipliers."""
    text_lower = text.lower().strip()

    # Pattern: "4 Crore 85 Lakhs" or "4.85 Crore"
    total = 0
    found_multiplier = False

    # Match patterns like "8.67 Crore" or "4 Crore 85 Lakhs"
    pattern = r"([\d,.]+)\s*(crores?|cr|lakhs?|lacs?|thousand)"
    matches = re.finditer(pattern, text_lower)

    for match in matches:
        num_str = match.group(1).replace(",", "")
        multiplier_word = match.group(2)
        try:
            num = float(num_str)
            multiplier = _MULTIPLIERS.get(multiplier_word, 1)
            total += num * multiplier
            found_multiplier = True
        except ValueError:
            continue

    if found_multiplier:
        return int(total)

    # Check for standalone multiplier words without preceding number
    # e.g., just "5Cr" without space
    pattern_no_space = r"([\d,.]+)(cr|crore|lakh|lakhs)"
    match = re.search(pattern_no_space, text_lower)
    if match:
        num_str = match.group(1).replace(",", "")
        multiplier_word = match.group(2)
        try:
            num = float(num_str)
            multiplier = _MULTIPLIERS.get(multiplier_word, 1)
            return int(num * multiplier)
        except ValueError:
            pass

    return None


def _try_parse_word_format(text: str) -> Optional[int]:
    """Try parsing word-based currency (e.g., 'Five Crore')."""
    text_lower = text.lower().strip()

    # Check if any multiplier word is present
    has_multiplier = any(m in text_lower for m in _MULTIPLIERS)
    if not has_multiplier:
        return None

    # Try to extract number words
    total = 0
    words = re.split(r"[\s,]+", text_lower)

    current_number = 0
    for word in words:
        word = word.strip()
        if word in _WORD_TO_NUM:
            val = _WORD_TO_NUM[word]
            if val == 100:
                current_number = (current_number if current_number else 1) * 100
            else:
                current_number += val
        elif word in _MULTIPLIERS:
            multiplier = _MULTIPLIERS[word]
            total += (current_number if current_number else 1) * multiplier
            current_number = 0

    total += current_number
    return int(total) if total > 0 else None


def _try_parse_plain_number(text: str) -> Optional[float]:
    """Try parsing as a plain number (with or without Indian commas).

    Returns float to allow unit multiplication for decimal table values.
    """
    # Remove Indian-style commas: 5,00,00,000 → 50000000
    cleaned = text.replace(",", "").strip()

    try:
        value = float(cleaned)
        return value
    except ValueError:
        pass

    # Try extracting just digits and decimal point
    digits_only = re.sub(r"[^\d.]", "", text)
    if digits_only:
        try:
            return float(digits_only)
        except ValueError:
            pass

    return None


# ─── GSTIN Validation ────────────────────────────────────────────────────────

_GSTIN_PATTERN = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d[Z]{1}[A-Z\d]{1}$")


def validate_gstin(gstin: Optional[str]) -> bool:
    """Validate GSTIN format.

    GSTIN format: 2-digit state code + 10-char PAN + 1 entity code + Z + checksum
    Example: 29AABCR4567K1Z5

    Args:
        gstin: The GSTIN string to validate.

    Returns:
        True if valid format, False otherwise.
    """
    if not gstin or not isinstance(gstin, str):
        return False

    gstin = gstin.strip()
    return bool(_GSTIN_PATTERN.match(gstin))


def extract_gstin_state_code(gstin: str) -> Optional[str]:
    """Extract the 2-digit state code from a valid GSTIN.

    Args:
        gstin: A valid GSTIN string.

    Returns:
        2-digit state code string, or None if invalid.
    """
    if not validate_gstin(gstin):
        return None
    return gstin[:2]


# ─── PAN Validation ──────────────────────────────────────────────────────────

_PAN_PATTERN = re.compile(r"^[A-Z]{5}\d{4}[A-Z]$")


def validate_pan(pan: Optional[str]) -> bool:
    """Validate PAN (Permanent Account Number) format.

    PAN format: 5 letters + 4 digits + 1 letter (e.g., AABCR4567K)

    Args:
        pan: The PAN string to validate.

    Returns:
        True if valid format, False otherwise.
    """
    if not pan or not isinstance(pan, str):
        return False

    pan = pan.strip()
    return bool(_PAN_PATTERN.match(pan))


# ─── Date Parsing ────────────────────────────────────────────────────────────


def parse_indian_date(text: str) -> Optional[date]:
    """Parse dates in various Indian formats.

    Handles:
    - DD/MM/YYYY (15/04/2025)
    - DD-MM-YYYY (15-04-2025)
    - YYYY-MM-DD (2025-04-15) ISO format
    - DDth Month YYYY (15th April 2025)
    - DD-Mon-YYYY (15-Apr-2025)
    - Month DD, YYYY (April 15, 2025)
    - With ordinal suffixes (1st, 2nd, 3rd, 22nd)

    Args:
        text: The text containing a date.

    Returns:
        A date object, or None if parsing fails.
    """
    if not text or not text.strip():
        return None

    text = text.strip()

    # Remove ordinal suffixes
    text_clean = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", text, flags=re.IGNORECASE)

    # Try ISO format: YYYY-MM-DD
    match = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", text_clean)
    if match:
        return _safe_date(int(match.group(1)), int(match.group(2)), int(match.group(3)))

    # Try DD/MM/YYYY or DD-MM-YYYY
    match = re.match(r"^(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})$", text_clean)
    if match:
        day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
        return _safe_date(year, month, day)

    # Try "DD Month YYYY" or "DD Mon YYYY"
    match = re.match(
        r"^(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})$", text_clean
    )
    if match:
        day = int(match.group(1))
        month_str = match.group(2).lower()
        year = int(match.group(3))
        month = _MONTHS.get(month_str)
        if month:
            return _safe_date(year, month, day)

    # Try "DD-Mon-YYYY" (e.g., 15-Apr-2025)
    match = re.match(r"^(\d{1,2})-([A-Za-z]+)-(\d{4})$", text_clean)
    if match:
        day = int(match.group(1))
        month_str = match.group(2).lower()
        year = int(match.group(3))
        month = _MONTHS.get(month_str)
        if month:
            return _safe_date(year, month, day)

    # Try "Month DD, YYYY" (e.g., April 15, 2025)
    match = re.match(r"^([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})$", text_clean)
    if match:
        month_str = match.group(1).lower()
        day = int(match.group(2))
        year = int(match.group(3))
        month = _MONTHS.get(month_str)
        if month:
            return _safe_date(year, month, day)

    return None


def _safe_date(year: int, month: int, day: int) -> Optional[date]:
    """Create a date object safely, returning None on invalid dates."""
    try:
        return date(year, month, day)
    except (ValueError, OverflowError):
        return None
