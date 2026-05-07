"""Named Entity Recognition (NER) Extractor.

Extracts structured entities from document text:
- MONEY: Monetary values in Indian formats
- DATE: Dates in various formats
- GSTIN: GST Identification Numbers
- PAN: Permanent Account Numbers
- ORG: Organization names
- CERT_NO: Certificate/registration numbers

For prototype: regex-based extraction with Indian format awareness.
For production: fine-tuned spaCy NER pipeline.
"""

import re
from dataclasses import dataclass
from datetime import date
from typing import Optional

from app.utils.indian_formats import parse_indian_currency, parse_indian_date, validate_gstin


@dataclass
class Entity:
    """A single extracted entity."""

    type: str  # MONEY, DATE, GSTIN, PAN, ORG, CERT_NO
    value: any  # Parsed value (int for money, date for dates, str for others)
    source_text: str  # Original text span
    start: int  # Start character position
    end: int  # End character position
    confidence: float = 0.9


def extract_entities(text: str, context_unit: Optional[str] = None) -> list[Entity]:
    """Extract all structured entities from text.

    Args:
        text: The document text to extract entities from.
        context_unit: Optional unit context (e.g., 'lakhs' for table values).

    Returns:
        List of Entity objects found in the text.
    """
    if not text:
        return []

    entities: list[Entity] = []

    entities.extend(_extract_money(text, context_unit))
    entities.extend(_extract_dates(text))
    entities.extend(_extract_gstin(text))
    entities.extend(_extract_organizations(text))
    entities.extend(_extract_certificate_numbers(text))

    # Sort by position
    entities.sort(key=lambda e: e.start)
    return entities


def _extract_money(text: str, context_unit: Optional[str] = None) -> list[Entity]:
    """Extract monetary values from text."""
    entities = []

    # Pattern 1: ₹X,XX,XX,XXX or Rs. X,XX,XX,XXX/-
    pattern_indian = r"(₹|Rs\.?\s*)([\d,]+(?:\.\d+)?)\s*(?:/-|/-)?"
    for match in re.finditer(pattern_indian, text):
        full_match = match.group(0)
        num_str = match.group(2)
        value = parse_indian_currency(full_match)
        if value is not None:
            entities.append(Entity(
                type="MONEY",
                value=value,
                source_text=full_match.strip(),
                start=match.start(),
                end=match.end(),
            ))

    # Pattern 2: X Crore / X Lakh / X.XX Crore
    pattern_multiplier = r"([\d,.]+)\s*(crores?|cr|lakhs?|lacs?)"
    for match in re.finditer(pattern_multiplier, text, re.IGNORECASE):
        full_match = match.group(0)
        value = parse_indian_currency(full_match)
        if value is not None and not _overlaps(entities, match.start(), match.end()):
            entities.append(Entity(
                type="MONEY",
                value=value,
                source_text=full_match.strip(),
                start=match.start(),
                end=match.end(),
            ))

    # Pattern 3: Standalone Indian-format numbers (context-dependent)
    if context_unit:
        pattern_plain = r"(?<!\d)([\d,]+\.\d+)(?!\d)"
        for match in re.finditer(pattern_plain, text):
            num_str = match.group(1)
            value = parse_indian_currency(num_str, unit=context_unit)
            if value is not None and not _overlaps(entities, match.start(), match.end()):
                entities.append(Entity(
                    type="MONEY",
                    value=value,
                    source_text=num_str,
                    start=match.start(),
                    end=match.end(),
                    confidence=0.7,  # Lower confidence for context-inferred
                ))

    return entities


def _extract_dates(text: str) -> list[Entity]:
    """Extract dates from text."""
    entities = []

    # Pattern: DD/MM/YYYY or DD-MM-YYYY
    pattern_numeric = r"\b(\d{1,2}[/\-]\d{1,2}[/\-]\d{4})\b"
    for match in re.finditer(pattern_numeric, text):
        date_str = match.group(1)
        parsed = parse_indian_date(date_str)
        if parsed:
            entities.append(Entity(
                type="DATE",
                value=parsed,
                source_text=date_str,
                start=match.start(),
                end=match.end(),
            ))

    # Pattern: DDth Month YYYY or DD Month YYYY
    pattern_text = r"\b(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})\b"
    for match in re.finditer(pattern_text, text, re.IGNORECASE):
        date_str = match.group(1)
        parsed = parse_indian_date(date_str)
        if parsed and not _overlaps(entities, match.start(), match.end()):
            entities.append(Entity(
                type="DATE",
                value=parsed,
                source_text=date_str,
                start=match.start(),
                end=match.end(),
            ))

    # Pattern: DD-Mon-YYYY (e.g., 15-Apr-2025)
    pattern_short = r"\b(\d{1,2}-(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-\d{4})\b"
    for match in re.finditer(pattern_short, text, re.IGNORECASE):
        date_str = match.group(1)
        parsed = parse_indian_date(date_str)
        if parsed and not _overlaps(entities, match.start(), match.end()):
            entities.append(Entity(
                type="DATE",
                value=parsed,
                source_text=date_str,
                start=match.start(),
                end=match.end(),
            ))

    return entities


def _extract_gstin(text: str) -> list[Entity]:
    """Extract GSTIN numbers from text."""
    entities = []

    # GSTIN pattern: 2 digits + 5 uppercase + 4 digits + 1 uppercase + 1 digit + Z + 1 alphanumeric
    pattern = r"\b(\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d])\b"
    for match in re.finditer(pattern, text):
        gstin = match.group(1)
        if validate_gstin(gstin):
            entities.append(Entity(
                type="GSTIN",
                value=gstin,
                source_text=gstin,
                start=match.start(),
                end=match.end(),
            ))

    return entities


def _extract_organizations(text: str) -> list[Entity]:
    """Extract organization names from text."""
    entities = []

    # Pattern: M/s Company Name (common in Indian docs)
    pattern_ms = r"M/s\.?\s+([A-Z][A-Za-z\s&.]+(?:Private\s+Limited|Pvt\.?\s*Ltd\.?|Limited|LLP|LLC)?)"
    for match in re.finditer(pattern_ms, text):
        org_name = match.group(1).strip()
        if len(org_name) > 3:
            entities.append(Entity(
                type="ORG",
                value=org_name,
                source_text=match.group(0).strip(),
                start=match.start(),
                end=match.end(),
                confidence=0.85,
            ))

    # Pattern: Known government bodies
    gov_patterns = [
        r"\b(CPWD|MES|NHAI|BDA|PWD|CRPF|CISF|BSF)\b",
        r"\b(Karnataka\s+PWD|Executive\s+Engineer|Superintending\s+Engineer)\b",
    ]
    for pattern in gov_patterns:
        for match in re.finditer(pattern, text):
            if not _overlaps(entities, match.start(), match.end()):
                entities.append(Entity(
                    type="ORG",
                    value=match.group(0).strip(),
                    source_text=match.group(0).strip(),
                    start=match.start(),
                    end=match.end(),
                    confidence=0.8,
                ))

    return entities


def _extract_certificate_numbers(text: str) -> list[Entity]:
    """Extract certificate and registration numbers."""
    entities = []

    # CIN pattern: Letter + 5 digits + 2 letters + 4 digits + 3 letters + 6 digits
    cin_pattern = r"\b([A-Z]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6})\b"
    for match in re.finditer(cin_pattern, text):
        entities.append(Entity(
            type="CERT_NO",
            value=match.group(1),
            source_text=match.group(1),
            start=match.start(),
            end=match.end(),
        ))

    # Generic certificate number patterns (after keywords)
    cert_keywords = r"(?:Certificate\s*No\.?|Cert\.?\s*No\.?|Registration\s*No\.?|Reference\s*No\.?|CIN)\s*:?\s*"
    cert_value = r"([A-Z0-9][A-Z0-9/\-_.]{4,30})"
    pattern = cert_keywords + cert_value
    for match in re.finditer(pattern, text, re.IGNORECASE):
        cert_no = match.group(1).strip()
        if not _overlaps(entities, match.start(), match.end()):
            entities.append(Entity(
                type="CERT_NO",
                value=cert_no,
                source_text=cert_no,
                start=match.start(1),
                end=match.end(1),
                confidence=0.8,
            ))

    return entities


def _overlaps(entities: list[Entity], start: int, end: int) -> bool:
    """Check if a span overlaps with any existing entity."""
    for e in entities:
        if start < e.end and end > e.start:
            return True
    return False
