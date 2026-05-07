"""Integration tests for document ingestion pipeline.

Tests the full flow of:
1. Receiving a document (various formats)
2. Quality assessment
3. Text extraction (OCR if needed)
4. Document classification
5. Entity extraction
"""

import pytest
from pathlib import Path


class TestDocumentIngestion:
    """Test the document ingestion pipeline."""

    def test_ingest_markdown_document(self, bidder_1_dir: Path):
        """Should successfully ingest and parse a markdown document."""
        from app.services.document_service import ingest_document

        doc_path = bidder_1_dir / "financial_statement.md"
        result = ingest_document(doc_path)

        assert result.status == "success"
        assert result.text_content is not None
        assert len(result.text_content) > 100
        assert result.doc_type is not None

    def test_ingest_extracts_entities(self, bidder_1_dir: Path):
        """Ingestion should extract structured entities from the document."""
        from app.services.document_service import ingest_document

        doc_path = bidder_1_dir / "financial_statement.md"
        result = ingest_document(doc_path)

        assert result.entities is not None
        assert len(result.entities) > 0

        # Should find money entities in a financial statement
        money_entities = [e for e in result.entities if e.type == "MONEY"]
        assert len(money_entities) >= 3  # At least 3 years of turnover

    def test_ingest_classifies_document(self, bidder_1_dir: Path):
        """Ingestion should classify the document type."""
        from app.services.document_service import ingest_document

        # Financial statement
        result = ingest_document(bidder_1_dir / "financial_statement.md")
        assert result.doc_type == "financial_statement"

        # GST certificate
        result = ingest_document(bidder_1_dir / "gst_certificate.md")
        assert result.doc_type == "gst_certificate"

    def test_ingest_handles_empty_file(self, tmp_path: Path):
        """Empty file should be handled gracefully."""
        from app.services.document_service import ingest_document

        empty_file = tmp_path / "empty.md"
        empty_file.write_text("")
        result = ingest_document(empty_file)

        assert result.status == "error" or result.doc_type == "unknown"

    def test_ingest_returns_quality_score(self, bidder_1_dir: Path):
        """Ingestion should include a document quality assessment."""
        from app.services.document_service import ingest_document

        result = ingest_document(bidder_1_dir / "financial_statement.md")
        assert result.quality_score is not None
        assert 0.0 <= result.quality_score <= 1.0


class TestBulkIngestion:
    """Test ingesting multiple documents for a single bidder."""

    def test_ingest_all_bidder_documents(self, bidder_1_dir: Path):
        """Should successfully ingest all documents in a bidder folder."""
        from app.services.document_service import ingest_bidder_folder

        results = ingest_bidder_folder(bidder_1_dir)

        assert len(results) == 5  # 5 documents for bidder 1
        assert all(r.status == "success" for r in results)

        # Check all document types are identified
        doc_types = {r.doc_type for r in results}
        assert "financial_statement" in doc_types
        assert "gst_certificate" in doc_types
        assert "iso_certificate" in doc_types
        assert "experience_certificate" in doc_types
        assert "company_profile" in doc_types

    def test_ingest_bidder_with_missing_documents(self, bidder_2_dir: Path):
        """Bidder with fewer documents should still process successfully."""
        from app.services.document_service import ingest_bidder_folder

        results = ingest_bidder_folder(bidder_2_dir)

        assert len(results) == 4  # Bidder 2 has no ISO certificate
        assert all(r.status == "success" for r in results)

        doc_types = {r.doc_type for r in results}
        assert "iso_certificate" not in doc_types  # Missing
