TenderIQ — AI-Based Tender Evaluation & Eligibility Analysis Platform
Implementation Plan
1. Project Overview
1.1 Problem Statement
Government organisations like CRPF issue tenders with detailed eligibility criteria spread across many pages of formal legal language. Private companies respond with bids containing supporting documents in varied formats — typed PDFs, scanned copies, Word files, photographs of certificates. Evaluating whether each bidder meets the stated criteria is currently manual, slow, inconsistent across evaluators, prone to oversight, and hard to audit. A single tender with 10 bidders can consume days of committee time cross-checking hundreds of pages.

1.2 Solution
TenderIQ is an AI-powered platform that automates tender eligibility evaluation by:

Extracting structured eligibility criteria from tender documents using LLM + NER
Parsing bidder submissions across all document formats using multimodal AI + specialized ML models
Evaluating each bidder against each criterion with explainable, auditable verdicts
Routing ambiguous cases to human reviewers instead of silently disqualifying
Producing consolidated evaluation reports with complete audit trails
1.3 Key Differentiators
Hybrid AI architecture (Agents + LLM + ML Models + Rule Engine) — not just API wrapping
Explainability at every decision point — every verdict traces to source document, page, and extracted value
Zero silent disqualifications — ambiguous cases are surfaced with reasons
Format-agnostic document handling — scans, photos, typed PDFs, Word files
Production-grade architecture with test-driven development
1.4 Target Users
Persona	Portal	Role in System
Procurement Officer	Operator Portal	Uploads tender, reviews extracted criteria, confirms evaluations, exports reports
Evaluation Committee	Operator Portal	Reviews flagged ambiguous cases, makes final decisions
Auditor	Operator Portal	Queries decision logs, verifies explainability chain
Contractor/Bidder	Contractor Portal	Submits bids, uploads documents, tracks submission status, views own performance
Citizen/Public	Public Portal (no login)	Views active tenders, published awards, aggregate KPIs for transparency
2. Architecture
2.1 High-Level System Architecture
┌─────────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js 14)                         │
│                                                                     │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │ PUBLIC PORTAL (default, no auth)                                │ │
│  │ Landing | Active Tenders | Awards | Public KPIs | About         │ │
│  └────────────────────────────────────────────────────────────────┘ │
│  ┌──────────────────────────────┐ ┌──────────────────────────────┐ │
│  │ OPERATOR PORTAL (auth)       │ │ CONTRACTOR PORTAL (auth)     │ │
│  │ Dashboard | Tender Upload    │ │ My Dashboard | Available     │ │
│  │ Criteria | Evaluations       │ │ Tenders | Submit Bid         │ │
│  │ Review Queue | Reports       │ │ My Submissions | Performance │ │
│  │ Audit Trail | Analytics      │ │ Notifications | Profile      │ │
│  └──────────────────────────────┘ └──────────────────────────────┘ │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │ REST API (JSON) + WebSocket
┌─────────────────────────────────▼───────────────────────────────────┐
│                     BACKEND (FastAPI + Python)                        │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │              AGENTIC ORCHESTRATOR (LangGraph)                 │    │
│  │                                                              │    │
│  │  Coordinator Agent                                           │    │
│  │  ├── Criteria Extraction Agent                               │    │
│  │  ├── Bidder Parsing Agent                                    │    │
│  │  ├── Evaluation Agent                                        │    │
│  │  └── Report Generation Agent                                 │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────────────┐   │
│  │  LLM Layer     │  │  ML Models     │  │  Rule Engine        │   │
│  │  (Gemini API)  │  │  (Specialized) │  │  (Deterministic)    │   │
│  └────────────────┘  └────────────────┘  └─────────────────────┘   │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │  Services Layer                                                 │ │
│  │  ├── AuthService (dummy login, role management)                 │ │
│  │  ├── DocumentService (ingestion, OCR, parsing)                  │ │
│  │  ├── EvaluationService (criteria matching, verdicts)            │ │
│  │  ├── AuditService (immutable logging)                           │ │
│  │  └── ReportService (PDF generation)                             │ │
│  └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
         │              │              │
    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
    │PostgreSQL│   │  GCS    │   │ Redis   │
    │(metadata,│   │(uploaded│   │(task    │
    │ verdicts,│   │ docs)   │   │ queue)  │
    │ audit)   │   │         │   │         │
    └─────────┘   └─────────┘   └─────────┘
2.2 AI Pipeline Architecture (Hybrid Approach)
Document Input
      │
      ▼
┌─────────────────────┐
│ Document Quality     │ ◄── ML Model (CNN): blur detection, contrast, text density
│ Assessment           │     Decides: process automatically OR flag for manual review
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Document Type        │ ◄── ML Model (Zero-shot DistilBERT): classifies document
│ Classification       │     (financial_statement, certificate, experience_letter, etc.)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Text/Data Extraction │ ◄── Routes based on document type:
│ (Format-Aware)       │     • Digital PDF → PyMuPDF (direct text extraction)
└──────────┬──────────┘     • Scanned PDF/Photo → Google Document AI / Tesseract
           │                 • Word file → python-docx
           │                 • Tables → Table Transformer (Microsoft, open-source)
           ▼
┌─────────────────────┐
│ Entity Extraction    │ ◄── ML Model (spaCy custom NER):
│ (Structured)         │     Extracts ₹ amounts, dates, GSTIN, company names,
└──────────┬──────────┘     registration numbers in Indian formats
           │
           ▼
┌─────────────────────┐
│ Semantic             │ ◄── LLM (Gemini): interprets ambiguous text,
│ Interpretation       │     qualitative claims, legal language
└──────────┬──────────┘     Only invoked when NER/rules cannot resolve
           │
           ▼
┌─────────────────────┐
│ Criterion Matching   │ ◄── Rule Engine (deterministic):
│ & Verdict            │     • Numerical thresholds (turnover ≥ 5Cr)
└──────────┬──────────┘     • Date validity (cert not expired)
           │                 • Regex validation (GSTIN format)
           │                 • Document checklist (all mandatory docs present)
           │
           │                 ◄── LLM (Gemini): only for qualitative criteria
           │                     ("similar work" interpretation, ambiguous claims)
           ▼
┌─────────────────────┐
│ Confidence Scoring   │ ◄── ML Model (XGBoost/Logistic Regression):
│                      │     Calibrated probability based on extraction quality,
└──────────┬──────────┘     source document type, and match strength
           │
           ▼
┌─────────────────────┐
│ Verdict + Explanation│     Output: {verdict, confidence, explanation,
│ Output               │              source_doc, page, extracted_value}
└─────────────────────┘
2.3 Communication Rules (API Contract)
All communication between frontend and backend follows strict contracts:

Request/Response Format: JSON with typed schemas (Pydantic on backend, TypeScript interfaces on frontend)

API Versioning: All endpoints prefixed with /api/v1/

Error Handling Standard:

{
  "status": "error",
  "code": "VALIDATION_ERROR",
  "message": "Human-readable description",
  "details": { "field": "turnover", "reason": "Could not parse value" },
  "request_id": "uuid-v4",
  "timestamp": "ISO-8601"
}
Event Communication (Real-time):

WebSocket connection for evaluation progress updates
Server-Sent Events (SSE) as fallback
Events: evaluation.started, criterion.evaluated, evaluation.complete, review.required
Inter-Service Communication (Backend):

Agents communicate via structured message passing (LangGraph state)
Each agent receives typed input and produces typed output
All inter-agent messages are logged to audit trail
Idempotency:

All POST endpoints accept an Idempotency-Key header
Duplicate submissions return cached result, not re-processing
3. Frontend Design
3.1 Technology Choice
Technology	Version	Rationale
Next.js	14 (App Router)	Server components for fast initial load, API routes for BFF pattern, excellent DX
TypeScript	5.x	Type safety across the entire frontend, catches errors at compile time
Tailwind CSS	3.x	Utility-first, no bloated component library, full design control
shadcn/ui	Latest	Accessible, unstyled primitives we own (not a dependency). Copy-paste components we can customize fully
Framer Motion	Latest	Subtle, purposeful animations (page transitions, loading states, verdict reveals)
Recharts	Latest	Lightweight charting for dashboard KPIs
TanStack Query	5.x	Server state management, caching, optimistic updates
Zustand	Latest	Minimal client state (UI state only, not server data)
React Hook Form + Zod	Latest	Form handling with schema validation matching backend Pydantic models
Design Philosophy: The UI should feel like a professional SaaS product — clean, purposeful, information-dense where needed but never cluttered. Think Linear or Vercel dashboard aesthetic: generous whitespace, clear typography hierarchy, subtle depth through shadows not borders, purposeful color (not decorative).

3.2 Portal Architecture & Role-Based Access

3.2.1 Three-Portal Design

The application opens with a Public Portal by default — no login required. Two authenticated portals (Operator and Contractor) are accessible via a login button in the top-right corner of the public portal header.

┌─────────────────────────────────────────────────────────────────────────┐
│                         TenderIQ Platform                                │
│                                                                         │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    PUBLIC PORTAL (Default)                        │   │
│  │              No authentication required                          │   │
│  │              Landing page when user visits the app               │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                              │                                          │
│                    [Login Button → Modal]                               │
│                     ┌────────┴────────┐                                │
│                     │                  │                                │
│              ┌──────▼──────┐   ┌──────▼──────┐                        │
│              │  OPERATOR   │   │ CONTRACTOR  │                        │
│              │  PORTAL     │   │ PORTAL      │                        │
│              │  (Admin)    │   │ (Bidder)    │                        │
│              └─────────────┘   └─────────────┘                        │
└─────────────────────────────────────────────────────────────────────────┘

3.2.2 Login Flow

Login Trigger: A single "Sign In" button in the top-right corner of the public portal header.

Login Modal: Clicking "Sign In" opens a centered modal with two tabs:
- Tab 1: "Operator Login" (for procurement officers, evaluators, auditors)
- Tab 2: "Contractor Login" (for bidders/suppliers)

Prototype Authentication (Dummy):
- No real validation. Any email + password combination is accepted.
- Pre-filled demo credentials shown below the form for convenience:
  - Operator: officer@crpf.gov.in / demo1234
  - Contractor: rajendra@constructions.co.in / demo1234
- On submit, the system sets a role in local state (Zustand) and redirects to the appropriate portal.
- A "Logout" button in the authenticated portal header clears state and returns to public portal.

Session Persistence: Role stored in localStorage so refresh doesn't log out (prototype convenience).

3.2.3 Portal Access Matrix

Page / Feature                      | Public Portal      | Operator Portal    | Contractor Portal
------------------------------------|--------------------|--------------------|-------------------
Landing / Hero Page                 | ✅ View            | —                  | —
Active Tenders List                 | ✅ View (summary)  | ✅ View (full)     | ✅ View (relevant)
Tender Details (public info)        | ✅ View            | ✅ View + Edit     | ✅ View
Project Status / Progress           | ✅ View (high-level)| ✅ View (detailed)| ✅ View (own)
Published Awards                    | ✅ View            | ✅ View            | ✅ View
KPI Dashboard (public)              | ✅ View (aggregate)| —                  | —
Operator Dashboard                  | ❌                 | ✅ View            | ❌
Upload Tender                       | ❌                 | ✅ Edit            | ❌
Criteria Extraction                 | ❌                 | ✅ View + Edit     | ❌
Trigger Evaluation                  | ❌                 | ✅ Edit            | ❌
Evaluation Results Matrix           | ❌                 | ✅ View            | ❌
Review Queue                        | ❌                 | ✅ View + Edit     | ❌
Audit Trail                         | ❌                 | ✅ View            | ❌
Report Generation & Export          | ❌                 | ✅ Edit            | ❌
Analytics Dashboard (Demo)          | ❌                 | ✅ View            | ❌
Submit Bid / Upload Docs            | ❌                 | ❌                 | ✅ Edit
View Own Submissions                | ❌                 | ❌                 | ✅ View
Submission Status Tracker           | ❌                 | ❌                 | ✅ View
Contractor Performance Score        | ❌                 | ✅ View (all)      | ✅ View (own only)
Notifications / Alerts              | ❌                 | ✅ View            | ✅ View
Profile & Settings                  | ❌                 | ✅ Edit            | ✅ Edit

Legend: ✅ View = read-only | ✅ Edit = create/modify/delete | ❌ = no access (page hidden from nav)

3.2.4 Public Portal Pages (Default — No Login)

The public portal serves as the landing experience and transparency layer.

Page P1: Landing / Hero
- Clean hero section with tagline: "AI-Powered Transparency in Government Procurement"
- Three value proposition cards: Speed, Fairness, Accountability
- "How It Works" section with 4-step visual flow (Upload → Extract → Evaluate → Report)
- Statistics bar: "X Tenders Processed | Y Bidders Evaluated | Z% Faster Than Manual"
- CTA: "View Active Tenders" and "Sign In" button

Page P2: Active Tenders (Public View)
- List/card view of all published tenders
- Each card: Tender title, issuing department, estimated cost, submission deadline, status badge (Open/Closed/Under Evaluation)
- Click → Tender detail page (public info only: scope, eligibility summary, key dates)
- No bid details or evaluation results visible

Page P3: Published Awards & Contracts
- Table of completed evaluations with awarded contractor name, contract value, award date
- Demonstrates transparency — citizens can see who won and for how much
- Static/mock data for prototype

Page P4: Public KPI Dashboard
- Aggregate metrics: Average procurement cycle time, tenders this quarter, average bids per tender, digital adoption rate
- Simple bar/line charts with mock data
- No drill-down (operator-only)

Page P5: About / How It Works
- Explanation of the AI evaluation process
- Trust signals: "Explainable AI", "No Silent Disqualifications", "Complete Audit Trail"
- FAQ section

3.2.5 Operator Portal Pages (Login Required — Role: Operator)

The operator portal is the full-featured workspace for procurement officers, evaluation committees, and auditors.

Navigation Sidebar (Operator):
┌───────────────────────────┐
│ 🏠 Dashboard              │
│ 📄 Tenders                │
│    ├── All Tenders        │
│    ├── Upload New         │
│    └── Criteria Review    │
│ 👥 Bidders                │
│    ├── All Bidders        │
│    └── Documents          │
│ ✅ Evaluations            │
│    ├── Active             │
│    ├── Completed          │
│    └── Results Matrix     │
│ 🔍 Review Queue           │
│ 📊 Reports                │
│ 📋 Audit Trail            │
│ ───────────────────────── │
│ 📈 Analytics (Demo)       │
│ 🏆 Contractor Scores      │
│ ⚙️  Settings              │
└───────────────────────────┘

All pages from Section 3.3 (Dashboard, Tender Upload, Evaluation Results, Review Queue, Reports, Audit Trail) live under this portal.

3.2.6 Contractor Portal Pages (Login Required — Role: Contractor)

The contractor portal provides bidders with a streamlined interface to submit bids, track status, and view performance.

Navigation Sidebar (Contractor):
┌───────────────────────────┐
│ 🏠 My Dashboard           │
│ 📄 Available Tenders      │
│ 📤 My Submissions         │
│    ├── Active Bids        │
│    └── Past Bids          │
│ 📊 My Performance         │
│ 🔔 Notifications          │
│ 👤 Profile                │
└───────────────────────────┘

Page C1: Contractor Dashboard
- Summary cards: Active bids (count), Pending results, Performance score, Tenders available
- Recent activity: "Bid submitted for Tender X", "Evaluation complete for Tender Y"
- Upcoming deadlines (tenders closing soon)

Page C2: Available Tenders
- List of open tenders the contractor can bid on
- Each shows: title, department, estimated cost, deadline, eligibility summary
- "Apply / Submit Bid" button → goes to submission page

Page C3: Submit Bid (Upload Documents)
- Step-by-step wizard:
  - Step 1: Select tender (pre-filled if coming from tender detail)
  - Step 2: Upload documents (drag-and-drop, multi-file)
    - System shows required document checklist from tender
    - As files are uploaded, they get auto-classified (financial_statement, certificate, etc.)
    - Green checkmarks appear next to satisfied requirements
  - Step 3: Review & confirm submission
  - Step 4: Confirmation receipt with submission ID and timestamp

Page C4: My Submissions (Status Tracker)
- Table of all bids submitted by this contractor
- Columns: Tender name, Submission date, Status (Submitted / Under Evaluation / Eligible / Not Eligible / Needs Review), Actions
- Click → detailed view showing:
  - Which documents were submitted
  - Current evaluation status (if results published)
  - If "Not Eligible": which criteria failed (with explanation) — transparency for the bidder
  - If "Needs Review": notification that human review is pending

Page C5: My Performance Score
- Radar chart showing scores across dimensions: Timeliness, Quality, Compliance, Cost Management, Communication
- Historical trend line of overall score
- List of past projects with individual scores
- (Static/demo data for prototype)

Page C6: Notifications
- Timeline of events: "New tender published matching your profile", "Your bid is under evaluation", "Results published"
- Mark as read / unread

3.2.7 Routing & Layout Structure (Next.js App Router)

app/
├── (public)/                      # Public portal layout (no sidebar, clean header)
│   ├── layout.tsx                 # Public layout: header with logo + "Sign In" button
│   ├── page.tsx                   # Landing / Hero page
│   ├── tenders/
│   │   ├── page.tsx               # Active tenders list (public view)
│   │   └── [id]/page.tsx          # Tender detail (public info only)
│   ├── awards/page.tsx            # Published awards
│   ├── dashboard/page.tsx         # Public KPI dashboard
│   └── about/page.tsx             # How it works / FAQ
│
├── (operator)/                    # Operator portal layout (sidebar + header)
│   ├── layout.tsx                 # Operator layout: sidebar nav + top bar with user info
│   ├── dashboard/page.tsx         # Operator dashboard (KPIs, activity feed)
│   ├── tenders/
│   │   ├── page.tsx               # All tenders (operator view)
│   │   ├── upload/page.tsx        # Upload new tender
│   │   └── [id]/
│   │       ├── page.tsx           # Tender detail (full)
│   │       ├── criteria/page.tsx  # Criteria extraction & review
│   │       └── bidders/page.tsx   # Bidders for this tender
│   ├── evaluations/
│   │   ├── page.tsx               # All evaluations
│   │   └── [id]/page.tsx          # Evaluation results matrix
│   ├── reviews/page.tsx           # Review queue
│   ├── reports/page.tsx           # Reports list & generation
│   ├── audit/page.tsx             # Audit trail
│   ├── analytics/page.tsx         # Analytics dashboard (demo)
│   ├── contractors/page.tsx       # Contractor scores (all)
│   └── settings/page.tsx          # System settings
│
├── (contractor)/                  # Contractor portal layout (sidebar + header)
│   ├── layout.tsx                 # Contractor layout: simpler sidebar
│   ├── dashboard/page.tsx         # Contractor dashboard
│   ├── tenders/
│   │   ├── page.tsx               # Available tenders
│   │   └── [id]/
│   │       ├── page.tsx           # Tender detail
│   │       └── apply/page.tsx     # Submit bid (upload wizard)
│   ├── submissions/
│   │   ├── page.tsx               # My submissions list
│   │   └── [id]/page.tsx          # Submission detail + status
│   ├── performance/page.tsx       # My performance score
│   ├── notifications/page.tsx     # Notifications
│   └── profile/page.tsx           # Profile settings
│
├── login/page.tsx                 # Login page (standalone, no layout)
└── layout.tsx                     # Root layout (providers, fonts, theme)

3.2.8 Authentication Implementation (Prototype — Dummy)

// stores/auth-store.ts (Zustand)
interface AuthState {
  isAuthenticated: boolean;
  role: 'public' | 'operator' | 'contractor';
  user: {
    name: string;
    email: string;
    department?: string;   // for operator
    company?: string;      // for contractor
  } | null;
  login: (role: 'operator' | 'contractor', email: string) => void;
  logout: () => void;
}

// Demo users (no real validation)
const DEMO_USERS = {
  operator: {
    name: 'Priya Sharma',
    email: 'officer@crpf.gov.in',
    department: 'CRPF - Procurement Division'
  },
  contractor: {
    name: 'Rajendra Kumar',
    email: 'rajendra@constructions.co.in',
    company: 'Rajendra Construction Pvt. Ltd.'
  }
};

Route Protection (Middleware):
- If user visits /operator/* without operator role → redirect to login
- If user visits /contractor/* without contractor role → redirect to login
- Public routes are always accessible
- Login page redirects to appropriate portal if already authenticated

3.2.9 Header Design Per Portal

Public Portal Header:
┌─────────────────────────────────────────────────────────────────┐
│  🏛️ TenderIQ          Tenders  Awards  Dashboard  About  [Sign In] │
└─────────────────────────────────────────────────────────────────┘
- Clean, minimal. Logo + nav links + single Sign In button (right-aligned)
- Sign In button opens modal with Operator/Contractor tabs

Operator Portal Header:
┌─────────────────────────────────────────────────────────────────┐
│  ☰  🏛️ TenderIQ (Operator)     🔔 3    👤 Priya Sharma ▾      │
└─────────────────────────────────────────────────────────────────┘
- Hamburger (collapse sidebar) + Logo + Portal label + Notifications bell + User dropdown

Contractor Portal Header:
┌─────────────────────────────────────────────────────────────────┐
│  ☰  🏛️ TenderIQ (Contractor)   🔔 1    👤 Rajendra Kumar ▾    │
└─────────────────────────────────────────────────────────────────┘
- Same structure as operator but with contractor branding

3.2.10 Visual Differentiation Between Portals

Element         | Public                          | Operator                        | Contractor
----------------|--------------------------------|--------------------------------|---------------------------
Accent Color    | Indigo/Blue (trust, govt)      | Deep Teal/Green (authority)    | Warm Blue/Slate (professional)
Sidebar         | None (top nav only)            | Full sidebar with icons        | Compact sidebar
Header Badge    | None                           | "Operator Portal" chip         | "Contractor Portal" chip
Layout          | Full-width, marketing-style    | Sidebar + content (dashboard)  | Sidebar + content (simpler)
Typography      | Larger, more spacious          | Denser, information-rich       | Medium density
3.3 Operator Portal Pages (Detailed)
Page 1: Dashboard (Home)

KPI cards: Total tenders processed, Bidders evaluated, Avg processing time, Review queue count
Recent activity feed (last 5 evaluations with status badges)
Donut chart: Eligible vs Not Eligible vs Needs Review distribution
Bar chart: Processing time trend (last 30 days)
Quick actions: "New Evaluation", "View Review Queue"
Page 2: Tender Upload & Criteria Extraction

Drag-and-drop upload zone (accepts PDF, DOCX)
Processing animation (document being "read" by AI)
Extracted criteria displayed as editable cards:
Each card shows: criterion text, category badge (Technical/Financial/Compliance), mandatory/optional tag
Officer can edit, confirm, or flag each criterion
"Confirm Criteria" button locks them for evaluation
Page 3: Bidder Submissions

Table of bidders with upload status
Per-bidder: expandable row showing uploaded documents with type classification
Document preview panel (side drawer)
Bulk upload support (drag folder)
Page 4: Evaluation Results

Matrix view: Bidders (rows) × Criteria (columns)
Cell colors: Green (Eligible), Red (Not Eligible), Amber (Needs Review)
Click any cell → side panel with:
Verdict + confidence badge
Explanation text
Source document reference (clickable → opens doc at relevant page)
Extracted value highlighted
Filter by: verdict, confidence level, criterion category
Page 5: Review Queue

List of all "Needs Manual Review" items
Each item shows: bidder name, criterion, reason for ambiguity, AI's tentative assessment
Officer actions: Approve (accept AI suggestion), Override (mark eligible/ineligible), Add Note
Decision is logged with officer ID and timestamp
Page 6: Report Export

Preview of consolidated evaluation report
Sections: Summary table, per-bidder detailed breakdown, audit trail
Export options: PDF, Excel
Digital signature placeholder
Page 7: Audit Trail

Searchable, filterable log of all system actions
Columns: Timestamp, Action, Actor (AI model / Human), Input, Output, Confidence
Drill-down: click any entry to see full decision chain
Demo-Only Pages (Visible in Operator Portal but showing static/mock data):

Page 8: Analytics Dashboard (Demo)

Procurement cycle time trends
Cost savings visualization
Supplier performance heatmap
These show realistic static/mock data to demonstrate the platform's broader vision

Page 9: Contractor Performance (Demo)

Contractor scorecard view with radar charts (visible in Operator Portal for all contractors, and in Contractor Portal for own score only)
Historical performance timeline
Static data demonstrating the scoring algorithm concept
3.4 UI/UX Principles
Progressive Disclosure: Show summary first, details on demand. Never overwhelm with all data at once.
Status Visibility: Every async operation shows progress. The user always knows what the system is doing.
Confidence Communication: Color-coded badges (High = solid green, Medium = amber outline, Low = red dashed) make AI confidence instantly readable.
Source Traceability: Every AI-generated claim has a clickable link to the source. One click from verdict to evidence.
Keyboard Navigation: Power users can navigate entirely via keyboard. Tab order is logical.
Responsive but Desktop-First: Primary use is desktop (procurement officers at workstations). Mobile is readable but not optimized for input.
Dark/Light Mode: System preference respected. Both modes tested for contrast accessibility.
Loading States: Skeleton screens (not spinners) for content areas. Shimmer effect for cards loading.
Empty States: Helpful illustrations + CTAs when no data exists (not blank screens).
Micro-interactions: Subtle animations on verdict reveal, document classification, progress updates. Never gratuitous.
4. Backend Design
4.1 Technology Choice
Technology	Rationale
Python 3.11+	Best AI/ML ecosystem, async support, type hints
FastAPI	Async, auto-generated OpenAPI docs, Pydantic integration, dependency injection
LangGraph	Stateful agent orchestration with cycles, branching, human-in-the-loop
Pydantic v2	Data validation, serialization, schema generation
SQLAlchemy 2.0	Async ORM, type-safe queries
Alembic	Database migrations
Celery + Redis	Background task processing for long-running evaluations
pytest + pytest-asyncio	Testing framework
Docker	Containerization for consistent deployment
4.2 Project Structure
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Settings (env-based, Pydantic BaseSettings)
│   │
│   ├── api/                       # API layer (thin controllers)
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py            # Login/logout (dummy for prototype)
│   │   │   ├── public.py          # Public endpoints (no auth)
│   │   │   ├── tenders.py         # Tender CRUD + upload endpoints
│   │   │   ├── bidders.py         # Bidder management endpoints
│   │   │   ├── evaluations.py     # Trigger & retrieve evaluations
│   │   │   ├── reviews.py         # Human review queue endpoints
│   │   │   ├── reports.py         # Report generation & export
│   │   │   ├── audit.py           # Audit trail query endpoints
│   │   │   └── contractor.py      # Contractor-specific endpoints
│   │   └── deps.py                # Shared dependencies (auth, db session)
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── tender.py
│   │   ├── bidder.py
│   │   ├── criterion.py
│   │   ├── evaluation.py
│   │   ├── verdict.py
│   │   └── audit_log.py
│   │
│   ├── schemas/                   # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── tender.py
│   │   ├── bidder.py
│   │   ├── criterion.py
│   │   ├── evaluation.py
│   │   └── report.py
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── document_service.py    # Document ingestion, OCR, parsing
│   │   ├── evaluation_service.py  # Orchestrates full evaluation
│   │   ├── audit_service.py       # Immutable audit logging
│   │   └── report_service.py      # PDF/Excel report generation
│   │
│   ├── agents/                    # LangGraph agent definitions
│   │   ├── __init__.py
│   │   ├── coordinator.py         # Main orchestrator agent
│   │   ├── criteria_extractor.py  # Extracts criteria from tender
│   │   ├── bidder_parser.py       # Parses bidder documents
│   │   ├── evaluator.py           # Matches evidence to criteria
│   │   └── report_generator.py    # Generates explanations
│   │
│   ├── ml/                        # ML model inference
│   │   ├── __init__.py
│   │   ├── document_classifier.py # Document type classification
│   │   ├── ner_extractor.py       # Named entity recognition (amounts, dates)
│   │   ├── table_extractor.py     # Table detection and parsing
│   │   ├── quality_scorer.py      # Document quality assessment
│   │   └── confidence_scorer.py   # Verdict confidence calibration
│   │
│   ├── rules/                     # Deterministic rule engine
│   │   ├── __init__.py
│   │   ├── engine.py              # Rule execution framework
│   │   ├── numerical_rules.py     # Threshold comparisons
│   │   ├── date_rules.py          # Date validity checks
│   │   ├── format_rules.py        # Regex validations (GSTIN, PAN)
│   │   └── checklist_rules.py     # Document completeness checks
│   │
│   ├── integrations/              # External service clients
│   │   ├── __init__.py
│   │   ├── gemini_client.py       # Google Gemini API wrapper
│   │   ├── document_ai_client.py  # Google Document AI wrapper
│   │   ├── gcs_client.py          # Google Cloud Storage
│   │   └── redis_client.py        # Redis for caching/queues
│   │
│   └── utils/                     # Shared utilities
│       ├── __init__.py
│       ├── pdf_utils.py           # PDF manipulation helpers
│       ├── indian_formats.py      # Indian number/date parsing (Lakhs, Crores)
│       └── logging.py             # Structured logging setup
│
├── tests/                         # Test suite (mirrors app/ structure)
│   ├── __init__.py
│   ├── conftest.py                # Shared fixtures
│   ├── unit/
│   │   ├── test_rules_engine.py
│   │   ├── test_ner_extractor.py
│   │   ├── test_indian_formats.py
│   │   ├── test_document_classifier.py
│   │   └── test_confidence_scorer.py
│   ├── integration/
│   │   ├── test_evaluation_pipeline.py
│   │   ├── test_document_ingestion.py
│   │   └── test_agent_orchestration.py
│   └── e2e/
│       └── test_full_evaluation_flow.py
│
├── alembic/                       # Database migrations
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml                 # Dependencies (Poetry)
├── pytest.ini
└── .env.example
4.3 API Endpoints

# Authentication (dummy for prototype)
POST   /api/v1/auth/login              # Accept any credentials, return role + token
POST   /api/v1/auth/logout             # Clear session
GET    /api/v1/auth/me                 # Get current user info

# Public endpoints (no auth required)
GET    /api/v1/public/tenders              # Published tenders (summary view)
GET    /api/v1/public/tenders/{id}         # Tender public detail
GET    /api/v1/public/awards               # Published awards
GET    /api/v1/public/stats                # Aggregate KPIs for public dashboard

# Operator endpoints (requires operator role)
POST   /api/v1/tenders                    # Upload tender document
GET    /api/v1/tenders/{id}               # Get tender details
GET    /api/v1/tenders/{id}/criteria      # Get extracted criteria
PUT    /api/v1/tenders/{id}/criteria      # Confirm/edit criteria

POST   /api/v1/tenders/{id}/bidders       # Upload bidder documents
GET    /api/v1/tenders/{id}/bidders       # List bidders for a tender
GET    /api/v1/bidders/{id}/documents     # Get bidder's parsed documents

POST   /api/v1/evaluations                # Trigger evaluation for a tender
GET    /api/v1/evaluations/{id}           # Get evaluation results
GET    /api/v1/evaluations/{id}/verdicts  # Get all verdicts (matrix data)
WS     /api/v1/evaluations/{id}/stream    # WebSocket for live progress

GET    /api/v1/reviews                    # Get review queue items
PUT    /api/v1/reviews/{id}               # Submit human review decision

POST   /api/v1/reports/{evaluation_id}    # Generate report
GET    /api/v1/reports/{id}/download      # Download PDF/Excel

GET    /api/v1/audit                      # Query audit trail (paginated, filterable)
GET    /api/v1/audit/{entity_type}/{id}   # Audit trail for specific entity

# Contractor endpoints (requires contractor role)
GET    /api/v1/contractor/tenders           # Available tenders for bidding
POST   /api/v1/contractor/submissions       # Submit a bid (upload docs)
GET    /api/v1/contractor/submissions       # List own submissions
GET    /api/v1/contractor/submissions/{id}  # Submission detail + status
GET    /api/v1/contractor/performance       # Own performance score
GET    /api/v1/contractor/notifications     # Notifications feed

# System endpoints
GET    /api/v1/health                     # Health check
GET    /api/v1/metrics                    # System metrics
5. ML Models & AI Components
5.1 Model Registry
Model	Type	Framework	Input	Output	Latency Target
Document Classifier	Zero-shot classification	HuggingFace (DistilBERT)	Document text (first 512 tokens)	Category label + confidence	<200ms
NER Extractor	Named Entity Recognition	spaCy (custom pipeline)	Document text	Entities: MONEY, DATE, ORG, GSTIN, PAN, CERT_NO	<100ms
Table Extractor	Object Detection + OCR	Table Transformer (Microsoft)	PDF page image	Structured table data (rows × cols)	<2s per page
Quality Scorer	Image Classification	OpenCV + simple CNN	Document image	Quality score (0-1) + issues list	<150ms
Confidence Scorer	Binary Classification	scikit-learn (Logistic Regression)	Feature vector (extraction_quality, source_type, match_strength)	Calibrated probability (0-1)	<10ms
Gemini (Criteria Extraction)	LLM	Google Vertex AI	Tender text + structured prompt	JSON array of criteria objects	<5s
Gemini (Ambiguity Resolution)	LLM	Google Vertex AI	Criterion + bidder evidence + context	Interpretation + reasoning	<3s
5.2 When Each Component Is Used
IF document_is_uploaded:
    quality_score = QualityScorer(document_image)
    IF quality_score < 0.3:
        FLAG for manual review, skip automated processing
    
    doc_type = DocumentClassifier(document_text)
    
    IF doc_type == "financial_statement":
        tables = TableExtractor(document_pages)
        entities = NERExtractor(document_text)  # ₹ amounts, dates
        # Rule Engine handles: turnover >= threshold
        
    ELIF doc_type == "certificate" (GST, ISO, PAN):
        entities = NERExtractor(document_text)  # cert numbers, dates, status
        # Rule Engine handles: date validity, format validation
        
    ELIF doc_type == "experience_letter":
        entities = NERExtractor(document_text)  # project values, dates, org names
        # LLM handles: "Is this similar work?" (qualitative judgment)
        
    FOR each criterion:
        IF criterion.type == "numerical":
            verdict = RuleEngine.compare(extracted_value, threshold)
        ELIF criterion.type == "date_validity":
            verdict = RuleEngine.check_date(extracted_date, reference_date)
        ELIF criterion.type == "document_presence":
            verdict = RuleEngine.check_exists(doc_type in submitted_docs)
        ELIF criterion.type == "qualitative":
            verdict = LLM.interpret(criterion, evidence, context)
        
        confidence = ConfidenceScorer(extraction_quality, source_type, match_strength)
        
        IF confidence < 0.6:
            verdict = "NEEDS_MANUAL_REVIEW"
5.3 Model Training Strategy (for prototype)
Since we don't have labeled procurement data for training:

Model	Prototype Approach	Production Approach
Document Classifier	Zero-shot with predefined labels	Fine-tune on 500+ labeled procurement docs
NER	spaCy pre-trained + custom regex rules for Indian formats	Train custom NER on annotated procurement text
Table Extractor	Pre-trained Table Transformer weights	Fine-tune on Indian financial statement tables
Quality Scorer	OpenCV heuristics (blur, contrast, text density)	Train CNN on labeled good/poor quality scans
Confidence Scorer	Heuristic rules (if OCR confidence < X, lower score)	Train on human-reviewed evaluation outcomes
6. Rule Engine Design
6.1 Rule Categories
# Numerical Threshold Rules
class TurnoverRule:
    """Check if average annual turnover meets minimum threshold"""
    input: extracted_turnover_values (list of 3 years)
    threshold: minimum_average
    output: PASS / FAIL / INSUFFICIENT_DATA
    explanation: "Average turnover ₹{avg} vs required ₹{threshold}"

# Date Validity Rules  
class CertificateValidityRule:
    """Check if certificate is valid on submission date"""
    input: certificate_expiry_date, submission_date
    output: VALID / EXPIRED / CANNOT_DETERMINE
    explanation: "Certificate expires {date}, submission on {date}"

# Format Validation Rules
class GSTINValidationRule:
    """Validate GSTIN format and state code"""
    input: gstin_string
    pattern: r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d[Z]{1}[A-Z\d]{1}$"
    output: VALID_FORMAT / INVALID_FORMAT
    
# Document Checklist Rules
class MandatoryDocumentRule:
    """Check all mandatory documents are submitted"""
    input: list of classified documents
    required: list of mandatory document types
    output: COMPLETE / MISSING (with list of missing docs)

# Experience Counting Rules
class SimilarWorkCountRule:
    """Count qualifying similar works"""
    input: list of work certificates with values and types
    criteria: min_count, min_value_each, lookback_years, qualifying_types
    output: count_qualifying, PASS / FAIL
6.2 Rule Engine Architecture
class RuleEngine:
    """Deterministic, auditable rule execution"""
    
    def execute(self, rule_id, inputs, context) -> RuleResult:
        # 1. Validate inputs
        # 2. Execute rule logic (pure function, no side effects)
        # 3. Generate explanation
        # 4. Log to audit trail
        # 5. Return typed result
        
    # Every rule execution produces:
    RuleResult:
        rule_id: str
        verdict: "PASS" | "FAIL" | "INSUFFICIENT_DATA"
        confidence: 1.0  # Rules are always 100% confident in their logic
        explanation: str  # Human-readable
        inputs_used: dict  # What data was fed in
        computation: str  # Show the math/logic
7. Testing Strategy (Test-Driven Development)
7.1 Testing Pyramid
         ┌─────────┐
         │  E2E    │  ← 5 tests: full upload-to-report flow
         │ (Slow)  │
        ┌┴─────────┴┐
        │Integration │  ← 20 tests: API endpoints, agent pipelines, DB
        │ (Medium)   │
       ┌┴────────────┴┐
       │  Unit Tests   │  ← 100+ tests: rules, parsers, models, utils
       │  (Fast)       │
       └──────────────┘
7.2 What Gets Tested
Unit Tests (run in <10 seconds):

Rule engine: every rule with edge cases (boundary values, missing data, invalid formats)
Indian format parsing: "₹5,00,00,000", "Five Crore", "5 Cr", "50000000" all parse to same value
NER extraction: monetary values, dates, GSTIN, PAN from sample text
Document classifier: correct classification for each document type
Confidence scorer: correct calibration for known inputs
Date calculations
Revert








