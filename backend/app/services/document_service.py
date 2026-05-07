"""Document Service - ingestion, classification, and parsing pipeline.

Handles the full document processing flow:
1. Read file content (text extraction)
2. Assess document quality
3. Classify document type
4. Extract structured entities
5. Return parsed result
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from app.ml.document_classifier import classify_document, ClassificationResult
from app.ml.ner_extractor import extract_entities, Entity
from app.ml.confidence_scorer import calculate_confidence


@dataclass
class DocumentIngestionResult:
    """Result of ingesting a single document."""

    status: str  # "success" or "error"
    file_path: str
    text_content: Optional[str] = None
    doc_type: Optional[str] = None
    classification_confidence: float = 0.0
    entities: list = field(default_factory=list)
    quality_score: float = 0.0
    error_message: Optional[str] = None


@dataclass
class ParsedBidderData:
    """Structured data extracted from all bidder documents."""

    company_name: Optional[str] = None
    incorporation_date: Optional[str] = None
    gstin: Optional[str] = None
    gst_status: Optional[str] = None
    iso_valid_until: Optional[str] = None
    pan: Optional[str] = None
    turnover: Optional[dict] = None
    net_worth: Optional[int] = None
    similar_works: list = field(default_factory=list)
    documents_submitted: list = field(default_factory=list)


def ingest_document(file_path: Path) -> DocumentIngestionResult:
    """Ingest a single document through the full pipeline.

    Args:
        file_path: Path to the document file.

    Returns:
        DocumentIngestionResult with extracted data.
    """
    # Step 1: Read file content
    try:
        text_content = _extract_text(file_path)
    except Exception as e:
        return DocumentIngestionResult(
            status="error",
            file_path=str(file_path),
            error_message=f"Failed to read file: {str(e)}",
        )

    if not text_content or not text_content.strip():
        return DocumentIngestionResult(
            status="error",
            file_path=str(file_path),
            doc_type="unknown",
            text_content="",
            quality_score=0.0,
            error_message="File is empty or contains no readable text.",
        )

    # Step 2: Assess quality (for prototype: based on text length and structure)
    quality_score = _assess_quality(text_content)

    # Step 3: Classify document type
    classification = classify_document(text_content)

    # Step 4: Extract entities
    entities = extract_entities(text_content)

    return DocumentIngestionResult(
        status="success",
        file_path=str(file_path),
        text_content=text_content,
        doc_type=classification.doc_type,
        classification_confidence=classification.confidence,
        entities=entities,
        quality_score=quality_score,
    )


def classify_and_parse(file_path: Path) -> DocumentIngestionResult:
    """Classify and parse a single document (alias for ingest_document)."""
    return ingest_document(file_path)


def ingest_bidder_folder(folder_path: Path) -> list[DocumentIngestionResult]:
    """Ingest all documents in a bidder's folder.

    Args:
        folder_path: Path to the folder containing bidder documents.

    Returns:
        List of DocumentIngestionResult, one per file.
    """
    results = []
    supported_extensions = {".md", ".txt", ".pdf", ".docx"}

    for file_path in sorted(folder_path.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            result = ingest_document(file_path)
            results.append(result)

    return results


def parse_bidder_documents(documents: list[Path]) -> ParsedBidderData:
    """Parse all bidder documents and extract structured data.

    Processes each document, classifies it, extracts entities,
    and assembles a unified bidder data structure.

    Args:
        documents: List of file paths to bidder documents.

    Returns:
        ParsedBidderData with all extracted information.
    """
    bidder_data = ParsedBidderData()
    doc_types_found = []

    for doc_path in documents:
        result = ingest_document(doc_path)
        if result.status != "success":
            continue

        doc_types_found.append(result.doc_type)

        # Route to type-specific extraction
        if result.doc_type == "company_profile":
            _extract_company_profile_data(result, bidder_data)
        elif result.doc_type == "financial_statement":
            _extract_financial_data(result, bidder_data)
        elif result.doc_type == "gst_certificate":
            _extract_gst_data(result, bidder_data)
        elif result.doc_type == "iso_certificate":
            _extract_iso_data(result, bidder_data)
        elif result.doc_type == "experience_certificate":
            _extract_experience_data(result, bidder_data)

    bidder_data.documents_submitted = doc_types_found
    return bidder_data


# ─── Private Helpers ─────────────────────────────────────────────────────────


def _extract_text(file_path: Path) -> str:
    """Extract text content from a file based on its extension."""
    suffix = file_path.suffix.lower()

    if suffix in (".md", ".txt"):
        return file_path.read_text(encoding="utf-8")
    elif suffix == ".pdf":
        # For prototype: try PyMuPDF if available, else return empty
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(str(file_path))
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except ImportError:
            return file_path.read_text(encoding="utf-8", errors="ignore")
    elif suffix == ".docx":
        try:
            from docx import Document

            doc = Document(str(file_path))
            return "\n".join(p.text for p in doc.paragraphs)
        except ImportError:
            return ""
    else:
        return file_path.read_text(encoding="utf-8", errors="ignore")


def _assess_quality(text: str) -> float:
    """Assess document quality based on text characteristics.

    For prototype: heuristic based on text length, structure, and readability.
    For production: would use image-based CNN for scanned docs.
    """
    if not text:
        return 0.0

    score = 0.0

    # Length factor (longer = more content = better)
    length = len(text)
    if length > 2000:
        score += 0.3
    elif length > 500:
        score += 0.2
    elif length > 100:
        score += 0.1

    # Structure factor (has tables, headers, sections)
    import re

    if re.search(r"\|.*\|", text):  # Has table-like structure
        score += 0.2
    if re.search(r"^#+\s", text, re.MULTILINE):  # Has headers
        score += 0.1
    if re.search(r"\d{2}[A-Z]{5}\d{4}", text):  # Has structured IDs
        score += 0.1

    # Readability factor (ratio of alphanumeric to total)
    alnum_ratio = sum(1 for c in text if c.isalnum()) / max(len(text), 1)
    if alnum_ratio > 0.4:
        score += 0.2
    elif alnum_ratio > 0.2:
        score += 0.1

    # Cap at 1.0
    return min(score, 1.0)


def _extract_company_profile_data(
    result: DocumentIngestionResult, bidder_data: ParsedBidderData
) -> None:
    """Extract data from a company profile document."""
    import re

    text = result.text_content or ""

    # Extract company name
    name_match = re.search(
        r"(?:Legal\s*Name|Company\s*Name|Trade\s*Name)\s*[:\|]\s*(.+?)(?:\n|\|)",
        text,
        re.IGNORECASE,
    )
    if name_match:
        bidder_data.company_name = name_match.group(1).strip()
    else:
        # Try M/s pattern
        ms_match = re.search(r"M/s\.?\s+([A-Z][A-Za-z\s&.]+(?:Private\s+Limited|Pvt\.?\s*Ltd\.?|LLP|Limited)?)", text)
        if ms_match:
            bidder_data.company_name = ms_match.group(1).strip()

    # Extract incorporation date
    date_patterns = [
        r"(?:Date\s*of\s*(?:Incorporation|Establishment))\s*[:\|]\s*\*{0,2}\s*(.+?)(?:\n|\||\*{2})",
        r"\|\s*\*{0,2}Date\s*of\s*(?:Incorporation|Establishment)\*{0,2}\s*\|\s*(.+?)\s*\|",
    ]
    for pattern in date_patterns:
        date_match = re.search(pattern, text, re.IGNORECASE)
        if date_match:
            from app.utils.indian_formats import parse_indian_date

            date_str = date_match.group(1).strip().strip("*| ")
            parsed = parse_indian_date(date_str)
            if parsed:
                bidder_data.incorporation_date = str(parsed)
                break

    # Extract GSTIN from entities
    gstin_entities = [e for e in result.entities if e.type == "GSTIN"]
    if gstin_entities:
        bidder_data.gstin = gstin_entities[0].value


def _extract_financial_data(
    result: DocumentIngestionResult, bidder_data: ParsedBidderData
) -> None:
    """Extract data from a financial statement."""
    import re

    text = result.text_content or ""

    # Extract turnover values
    money_entities = [e for e in result.entities if e.type == "MONEY"]

    # Try to find turnover by year pattern
    turnover = {}
    fy_pattern = r"FY\s*(\d{4}-\d{2})\s*[:\|]?\s*(?:₹|Rs\.?)?\s*([\d,]+(?:\.\d+)?)"
    for match in re.finditer(fy_pattern, text):
        year = match.group(1)
        from app.utils.indian_formats import parse_indian_currency

        value = parse_indian_currency(match.group(2))
        if value:
            turnover[year] = value

    # If pattern didn't work, try extracting from "Revenue from Operations" rows
    if not turnover:
        revenue_pattern = r"Revenue\s*from\s*Operations.*?([\d,.]+).*?([\d,.]+).*?([\d,.]+)"
        match = re.search(revenue_pattern, text, re.DOTALL)
        if match:
            from app.utils.indian_formats import parse_indian_currency

            # Check if values are in Lakhs (common in Indian financial statements)
            is_lakhs = "in Lakhs" in text or "₹ in Lakhs" in text
            unit = "lakhs" if is_lakhs else None

            years = ["2023-24", "2022-23", "2021-22"]
            for i, year in enumerate(years):
                val = parse_indian_currency(match.group(i + 1), unit=unit)
                if val:
                    turnover[year] = val

    if turnover:
        bidder_data.turnover = turnover

    # Extract net worth
    nw_pattern = r"Net\s*Worth.*?₹?\s*([\d,]+(?:\.\d+)?)\s*(?:\(|Lakhs|Crore)?"
    nw_match = re.search(nw_pattern, text, re.IGNORECASE)
    if nw_match:
        from app.utils.indian_formats import parse_indian_currency

        nw_text = nw_match.group(0)
        # Check for explicit value
        nw_value_match = re.search(r"₹([\d,]+)", nw_text)
        if nw_value_match:
            bidder_data.net_worth = parse_indian_currency(nw_value_match.group(1))


def _extract_gst_data(
    result: DocumentIngestionResult, bidder_data: ParsedBidderData
) -> None:
    """Extract data from a GST certificate."""
    import re

    text = result.text_content or ""

    # Extract GSTIN
    gstin_entities = [e for e in result.entities if e.type == "GSTIN"]
    if gstin_entities:
        bidder_data.gstin = gstin_entities[0].value

    # Extract status
    if re.search(r"Status:\s*ACTIVE", text, re.IGNORECASE):
        bidder_data.gst_status = "ACTIVE"
    elif re.search(r"Status:\s*INACTIVE|CANCELLED|SUSPENDED", text, re.IGNORECASE):
        bidder_data.gst_status = "INACTIVE"


def _extract_iso_data(
    result: DocumentIngestionResult, bidder_data: ParsedBidderData
) -> None:
    """Extract data from an ISO certificate."""
    import re

    text = result.text_content or ""

    # Extract validity date - handle multiple formats
    # Format 1: "Valid Until: 9th December 2026"
    # Format 2: "| **Valid Until** | 9th December 2026 |" (markdown table)
    valid_patterns = [
        r"Valid\s*Until\s*[:\|]?\s*\*{0,2}\s*(.+?)(?:\n|\||\*{2})",
        r"\|\s*\*{0,2}Valid\s*Until\*{0,2}\s*\|\s*(.+?)\s*\|",
    ]

    for pattern in valid_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            from app.utils.indian_formats import parse_indian_date

            date_str = match.group(1).strip().rstrip("*| ").strip()
            parsed = parse_indian_date(date_str)
            if parsed:
                bidder_data.iso_valid_until = str(parsed)
                return


def _extract_experience_data(
    result: DocumentIngestionResult, bidder_data: ParsedBidderData
) -> None:
    """Extract data from experience/work completion certificates."""
    import re

    text = result.text_content or ""

    # Split into individual certificate blocks
    blocks = re.split(r"(?=##\s*CERTIFICATE)", text, flags=re.IGNORECASE)

    for block in blocks:
        if not block.strip() or len(block) < 100:
            continue

        work_entry = {}

        # Extract value - handle markdown bold and table format
        # Patterns: "Final Bill Amount** | ₹4,92,35,000" or "Tendered Value: Rs 4,85,00,000"
        value_patterns = [
            r"(?:Final\s*Bill\s*Amount|Tendered\s*Value)\s*\*{0,2}\s*[:\|]?\s*\*{0,2}\s*(?:₹|Rs\.?)\s*([\d,]+)",
            r"\|\s*(?:₹|Rs\.?)\s*([\d,]+(?:\.\d+)?)\s*(?:/-)?",
        ]
        for pattern in value_patterns:
            value_match = re.search(pattern, block, re.IGNORECASE)
            if value_match:
                from app.utils.indian_formats import parse_indian_currency

                value = parse_indian_currency(value_match.group(1))
                if value and value >= 1000000:  # At least 10 Lakh to be a real project
                    work_entry["value"] = value
                    break

        # Extract completion year
        year_patterns = [
            r"(?:Actual\s*Completion)\s*\*{0,2}\s*[:\|]?\s*.*?(\d{4})",
            r"(?:Year\s*Completed?)\s*[:\|]?\s*(\d{4})",
        ]
        for pattern in year_patterns:
            year_match = re.search(pattern, block, re.IGNORECASE)
            if year_match:
                work_entry["year"] = int(year_match.group(1))
                break

        # Extract work type/name
        name_patterns = [
            r"\*{0,2}Name\s*of\s*Work\*{0,2}\s*[:\|]?\s*\*{0,2}\s*(.+?)(?:\n|\||\*{2})",
            r"\|\s*\*{0,2}Name\s*of\s*Work\*{0,2}\s*\|\s*(.+?)\s*\|",
        ]
        for pattern in name_patterns:
            name_match = re.search(pattern, block, re.IGNORECASE)
            if name_match:
                work_entry["type"] = name_match.group(1).strip().strip("*| ")
                break

        if "value" in work_entry and "year" in work_entry:
            bidder_data.similar_works.append(work_entry)
