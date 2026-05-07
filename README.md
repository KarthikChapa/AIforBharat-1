# TenderIQ — AI-Based Tender Evaluation & Eligibility Analysis

> **AI for Bharat Hackathon 2025** | Theme 3: AI-Based Tender Evaluation by CRPF
> PAN IIT Bangalore Alumni Association × Government of Karnataka

## What It Does

TenderIQ automates government tender eligibility evaluation. Upload a tender document and bidder submissions — the system extracts criteria, evaluates each bidder, and produces explainable verdicts with full audit trails.

**No bidder is silently disqualified.** Ambiguous cases are routed to human reviewers.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker (optional, for full stack)

### Backend (FastAPI)

```bash
cd backend
pip install -e ".[dev]"
pytest                          # Run all 140 tests
uvicorn app.main:app --reload   # Start API server at :8000
```

### Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev                     # Start at :3000
```

### Full Stack (Docker)

```bash
docker-compose up --build       # Backend :8000, Frontend :3000, DB :5432
```

## Project Structure

```
├── backend/                    # FastAPI + Python
│   ├── app/
│   │   ├── api/v1/            # REST endpoints (auth, public, operator, contractor)
│   │   ├── ml/                # ML models (classifier, NER, confidence scorer)
│   │   ├── rules/             # Deterministic rule engine
│   │   ├── services/          # Business logic (evaluation, documents, reports)
│   │   └── utils/             # Indian format parsing
│   └── tests/                 # 140 tests (unit + integration + e2e)
│
├── frontend/                   # Next.js 14 + TypeScript + Tailwind
│   └── src/
│       ├── app/               # Three portals: public, operator, contractor
│       ├── components/        # Shared UI components
│       ├── stores/            # Zustand auth store
│       └── lib/               # API client, utilities
│
├── test-documents/             # Synthetic test data (tender + 3 bidders)
├── deployment/                 # GCP deployment config (placeholder)
└── plan.md                     # Full implementation plan
```

## Three-Portal Architecture

| Portal | Access | Purpose |
|--------|--------|---------|
| **Public** | No login | Landing page, active tenders, published awards, KPIs |
| **Operator** | Login required | Upload tenders, run evaluations, review queue, audit trail |
| **Contractor** | Login required | Submit bids, track status, view performance score |

**Demo Credentials:**
- Operator: `officer@crpf.gov.in` / `demo1234`
- Contractor: `rajendra@constructions.co.in` / `demo1234`

## AI Architecture (Hybrid)

```
Document → Quality Check (ML) → Classification (ML) → Entity Extraction (NER)
    → Rule Engine (deterministic) + LLM (ambiguous cases)
    → Confidence Scoring (ML) → Verdict + Explanation
```

| Component | Role | When Used |
|-----------|------|-----------|
| **ML Models** | Document classification, NER, confidence scoring | Every document |
| **Rule Engine** | Numerical thresholds, date checks, format validation | Structured criteria |
| **LLM (Gemini)** | Criteria extraction, ambiguous text interpretation | Unstructured text only |

## Test Results

```
140 passed in 0.47s
├── Unit (93): rules, parsers, classifiers, NER, auth
├── Integration (40): pipeline, document ingestion, API endpoints
└── E2E (7): full evaluation flow for eligible/ineligible/ambiguous bidders
```

## Key Features

- Extracts 7 eligibility criteria from tender documents automatically
- Handles Indian formats: ₹ Crore/Lakh, GSTIN, PAN, Indian dates
- Evaluates bidders with per-criterion verdicts + explanations
- Routes ambiguous cases (confidence < 60%) to human review
- Complete audit trail for every automated decision
- Role-based access control (public/operator/contractor)

## Deployment

See `deployment/GCP_DEPLOYMENT.md` for GCP Cloud Run deployment configuration.

## License

Built for AI for Bharat Hackathon 2025. All rights reserved.
