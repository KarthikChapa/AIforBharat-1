# Test Documents for AI Tender Evaluation System

This folder contains synthetic/mock documents for testing the prototype. They mirror real Indian government procurement formats.

## Structure

```
test-documents/
├── tender/
│   └── sample_tender_construction.md    # Mock tender with eligibility criteria
├── bidders/
│   ├── bidder_1_eligible/               # Clearly eligible bidder
│   │   ├── company_profile.md
│   │   ├── financial_statement.md
│   │   ├── experience_certificates.md
│   │   ├── gst_certificate.md
│   │   └── iso_certificate.md
│   ├── bidder_2_ineligible/             # Clearly ineligible bidder
│   │   ├── company_profile.md
│   │   ├── financial_statement.md
│   │   ├── experience_certificates.md
│   │   └── gst_certificate.md
│   └── bidder_3_ambiguous/              # Ambiguous case (needs manual review)
│       ├── company_profile.md
│       ├── financial_statement.md
│       ├── experience_certificates.md
│       ├── gst_certificate.md
│       └── iso_certificate.md
└── expected_output/
    └── evaluation_results.json          # Expected evaluation output for validation
```

## Test Scenarios Covered

| Scenario | Bidder | Purpose |
|----------|--------|---------|
| All criteria met clearly | Bidder 1 | Tests happy path - system should mark ELIGIBLE |
| Turnover below threshold | Bidder 2 | Tests numerical comparison - should mark NOT ELIGIBLE |
| Missing ISO certificate | Bidder 2 | Tests document checklist - should mark NOT ELIGIBLE |
| Ambiguous experience claim | Bidder 3 | Tests human-in-the-loop - should flag NEEDS REVIEW |
| Scanned-style certificate | Bidder 3 | Tests OCR handling (simulated poor quality) |
| Date validity edge case | Bidder 3 | Tests date comparison logic |

## Tender Criteria Summary

The sample tender requires:
1. Minimum annual turnover of ₹5 Crore (average of last 3 years)
2. At least 3 similar construction projects completed in last 7 years (each ≥ ₹2 Crore)
3. Valid GST registration
4. ISO 9001:2015 certification (valid/not expired)
5. Minimum 5 years of operational experience
6. EMD (Earnest Money Deposit) of ₹10 Lakh
7. Not blacklisted by any government department

## Notes
- All data is fictional and created for testing purposes only
- Monetary values use Indian format (Lakhs/Crores)
- Documents simulate real formats (GST REG-06, ISO certificates, CA-certified financials)
- For the actual prototype, these will be converted to PDF format for realistic testing
