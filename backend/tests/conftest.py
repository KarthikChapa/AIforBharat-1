"""Shared test fixtures for TenderIQ test suite."""

import pytest
from pathlib import Path


# ─── Path Fixtures ───────────────────────────────────────────────────────────

@pytest.fixture
def test_documents_dir() -> Path:
    """Path to the test-documents directory."""
    return Path(__file__).parent.parent.parent / "test-documents"


@pytest.fixture
def sample_tender_path(test_documents_dir: Path) -> Path:
    """Path to the sample tender document."""
    return test_documents_dir / "tender" / "sample_tender_construction.md"


@pytest.fixture
def bidder_1_dir(test_documents_dir: Path) -> Path:
    """Path to bidder 1 (eligible) documents."""
    return test_documents_dir / "bidders" / "bidder_1_eligible"


@pytest.fixture
def bidder_2_dir(test_documents_dir: Path) -> Path:
    """Path to bidder 2 (ineligible) documents."""
    return test_documents_dir / "bidders" / "bidder_2_ineligible"


@pytest.fixture
def bidder_3_dir(test_documents_dir: Path) -> Path:
    """Path to bidder 3 (ambiguous) documents."""
    return test_documents_dir / "bidders" / "bidder_3_ambiguous"


# ─── Sample Data Fixtures ────────────────────────────────────────────────────

@pytest.fixture
def sample_criteria() -> list[dict]:
    """Sample extracted criteria for testing evaluation logic."""
    return [
        {
            "id": "C1",
            "category": "technical",
            "description": "Minimum 3 similar construction works completed in last 7 years, each >= Rs 2 Crore",
            "type": "mandatory",
            "threshold": {
                "min_projects": 3,
                "min_value_per_project": 20000000,
                "lookback_years": 7,
            },
        },
        {
            "id": "C2",
            "category": "technical",
            "description": "Minimum 5 years of continuous operation",
            "type": "mandatory",
            "threshold": {"min_years": 5},
        },
        {
            "id": "C4",
            "category": "financial",
            "description": "Average annual turnover >= Rs 5 Crore (last 3 FYs)",
            "type": "mandatory",
            "threshold": {
                "min_avg_turnover": 50000000,
                "years": ["2021-22", "2022-23", "2023-24"],
            },
        },
        {
            "id": "C5",
            "category": "financial",
            "description": "Positive net worth as on 31st March 2024",
            "type": "mandatory",
            "threshold": {"net_worth": "positive"},
        },
        {
            "id": "C6",
            "category": "compliance",
            "description": "Valid GST Registration (active status)",
            "type": "mandatory",
        },
        {
            "id": "C7",
            "category": "compliance",
            "description": "Valid ISO 9001:2015 certification (not expired)",
            "type": "mandatory",
            "threshold": {"valid_on_date": "2025-04-15"},
        },
    ]


@pytest.fixture
def sample_bidder_eligible() -> dict:
    """Sample data for an eligible bidder."""
    return {
        "name": "Rajendra Construction Private Limited",
        "incorporation_date": "2012-08-14",
        "gstin": "29AABCR4567K1Z5",
        "gst_status": "ACTIVE",
        "iso_valid_until": "2026-12-09",
        "turnover": {
            "2021-22": 74560000,
            "2022-23": 87230000,
            "2023-24": 98545000,
        },
        "net_worth": 53560000,
        "similar_works": [
            {"value": 49200000, "year": 2023, "type": "G+4 Residential"},
            {"value": 61800000, "year": 2024, "type": "G+5 Hostel"},
            {"value": 85200000, "year": 2022, "type": "G+4 Married Accommodation"},
            {"value": 30800000, "year": 2024, "type": "G+3 Community Centre"},
        ],
    }


@pytest.fixture
def sample_bidder_ineligible() -> dict:
    """Sample data for an ineligible bidder."""
    return {
        "name": "Gupta Builders",
        "incorporation_date": "2021-06-05",
        "gstin": "29ABCPG5678R1Z3",
        "gst_status": "ACTIVE",
        "iso_valid_until": None,  # No ISO certificate
        "turnover": {
            "2021-22": 7830000,
            "2022-23": 14260000,
            "2023-24": 18540000,
        },
        "net_worth": 5620000,
        "similar_works": [],  # No qualifying works
    }


@pytest.fixture
def sample_bidder_ambiguous() -> dict:
    """Sample data for an ambiguous bidder (needs manual review)."""
    return {
        "name": "Southern Infra Projects LLP",
        "incorporation_date": "2017-11-22",
        "gstin": "29ABYFS9876L1Z8",
        "gst_status": "ACTIVE",
        "iso_valid_until": "2025-01-04",  # Expired before submission
        "turnover": {
            "2021-22": 39850000,
            "2022-23": 48530000,
            "2023-24": 61280000,
        },
        "net_worth": 28580000,
        "similar_works": [
            {"value": 35200000, "year": 2023, "type": "G+3 Office Building"},
            # Ambiguous: sub-contract work
            {"value": 82000000, "year": 2024, "type": "G+12 Residential (sub-contract)"},
            # Ambiguous: G+2 only
            {"value": 21500000, "year": 2022, "type": "G+2 ITI Building"},
        ],
    }
