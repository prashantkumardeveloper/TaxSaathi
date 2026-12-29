# TaxSaathi

**Smart Tax Planning for Every Salaried Indian.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-taxsaathi--pearl.vercel.app-10B981?style=for-the-badge&logo=vercel&logoColor=white)](https://taxsaathi-pearl.vercel.app)

[![Next.js](https://img.shields.io/badge/Next.js-15%20App%20Router-000000?logo=next.js)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python%203.11+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-4-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-PostgreSQL%20%7C%20SQLite-D71F00)](https://www.sqlalchemy.org/)
[![Pytest](https://img.shields.io/badge/Tests-Pytest%20%2B%20Vitest%20%2B%20Playwright-10B981)](#testing)

---

## 🚀 Live Demo

**[Visit TaxSaathi – Live Application](https://taxsaathi-pearl.vercel.app)**

TaxSaathi is deployed and accessible online in production—with the Next.js frontend hosted on **Vercel** and the FastAPI tax engine + PostgreSQL database running on **Render**. Explore the interactive FY 2026-27 dashboard, regime comparator, Form 16 extraction pipeline, and AIS reconciler immediately in zero-key demo mode.

---

## Introduction

**TaxSaathi** is a production-quality, privacy-first Indian income tax planning platform built for **salaried employees**, **fresh graduates / first-jobbers**, **working professionals**, and **freelancers** (Section 44ADA). It combines **AI-assisted Form 16 & salary slip extraction** with a **100% deterministic Python tax engine** verified against Indian **FY 2026-27 (AY 2027-28)** rules under the **Income-tax Act, 2025 & Union Budget 2026-27**.

> **Core Principle:** AI may propose structured JSON fields extracted from messy PDFs, **but AI never decides final tax amounts.** Every slab, Section 87A rebate, marginal relief, surcharge cap, HRA exemption, and cess is computed deterministically in audited Python code.

---

## Problem Statement

Indian salaried taxpayers and early-career professionals often struggle with:
1. **Fragmented documents:** Salary breakups, HRA, 80C/80D/NPS claims, and TDS are scattered across Form 16 PDFs and monthly payslips.
2. **Regime confusion:** Deciding between the **New Tax Regime (Default)** (with ₹75,000 standard deduction, ₹12.75L effective zero-tax threshold, and 14% employer NPS) and the **Old Tax Regime** (HRA, 80C, 80D, 24(b)).
3. **Surprise year-end tax bills & AIS notices:** Unreported FD/savings interest or dividends in the Annual Information Statement (AIS) often trigger automated tax department mismatch notices.

---

## Solution Overview

TaxSaathi streamlines end-to-end tax planning into a unified workspace:
- **Document Extraction Pipeline:** Upload Form 16 or monthly salary slips (`PDF` / `PNG` / `JPG`) -> `pdfplumber` text extraction -> Tesseract OCR fallback -> configurable AI JSON extraction (or zero-key deterministic demo parser) -> arithmetic & missing-field validation -> manual review & correction.
- **Deterministic FY 2026-27 & FY 2025-26 Tax Engine:** Versioned rule modules with official source URLs, effective dates, Section 87A + 87A marginal relief, surcharge marginal relief (capped at 25% in New Regime), HRA Section 10(13A), and 4% Health & Education Cess.
- **Interactive Planning Tools:** Old vs New Regime comparison charts, HRA calculator, 80C/80D/NPS/Home Loan what-if simulator, monthly Apr–Mar TDS projection, AIS JSON/CSV import & mismatch detection, deadline calendar, and downloadable one-page PDF tax summaries.

---

## Key Features

- **16 Complete Application Pages:** Landing, Auth/Demo Login, Dashboard, Document Upload, Extracted Data Review, Tax Calculator, Old vs New Comparison, HRA Calculator, What-if Simulator, TDS Projection, AIS Reconciliation, Tax Deadline Planner, Tax Reports, Profile & Settings, Privacy & Data Management, and About / Help & Support.
- **Zero-Key Synthetic Demo Mode:** Fully functional out of the box with clearly labeled synthetic taxpayer data (`Aarav Sharma`), no paid AI API key required.
- **Confidence Scores & Arithmetic Guardrails:** Field-level confidence indicators, duplicate document detection (SHA-256), and gross-vs-component sum mismatch alerts.
- **Privacy & Security Controls:** Magic-byte file validation, non-public randomized upload storage, configurable automatic upload expiry, and 1-click full data deletion.
- **Production Deployed & CI/CD Ready:** Live Next.js frontend on [Vercel](https://taxsaathi-pearl.vercel.app) and FastAPI + PostgreSQL backend on Render with Alembic migrations (plus automatic SQLite fallback for local development).

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15 (App Router), TypeScript, Tailwind CSS v4, shadcn-style UI, Recharts, Lucide React, React Hook Form, Zod |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, `pdfplumber`, `pypdfium2`, `pytesseract`, ReportLab |
| **Database** | PostgreSQL (production) / SQLite (automatic local dev fallback) |
| **AI Extraction** | Configurable provider (`demo` deterministic parser / `openai` compatible structured JSON) |
| **Testing** | Pytest, Vitest + Testing Library, Playwright E2E |

---

## Architecture Diagram

```mermaid
flowchart LR
    U[Taxpayer Browser<br/>Next.js App Router + Tailwind + Recharts] -->|HTTPS REST / JSON + JWT| API[FastAPI Backend<br/>Pydantic Validation & Security]
    API --> AUTH[Auth & Privacy Service<br/>JWT + Expiry Cleanup]
    API --> PIPE[Extraction Pipeline<br/>pdfplumber -> Tesseract OCR -> AI/Regex JSON -> Validator]
    API --> ENGINE[Deterministic Tax Engine<br/>FY 2026-27 & FY 2025-26 Rules]
    API --> AIS[AIS Reconciler<br/>JSON/CSV Import & Variance Check]
    API --> PDF[ReportLab Generator<br/>1-Page A4 PDF Summary]
    API --> DB[(PostgreSQL / SQLite<br/>SQLAlchemy + Alembic)]
    PIPE --> STORE[(Private Upload Storage<br/>Non-Public + Auto-Expiry)]
```

## Document Extraction & Tax Flow

```mermaid
flowchart TD
    A[Upload Form 16 / Payslip PDF or Image] --> B{Magic Bytes & Size Valid?}
    B -- No --> ERR[Reject with 400/413]
    B -- Yes --> C[SHA-256 Duplicate Check + Private Store]
    C --> D[pdfplumber Text Extraction]
    D --> E{Sufficient Text Layer?}
    E -- No --> F[Tesseract OCR Fallback]
    E -- Yes --> G[Structured JSON Extraction<br/>AI Provider or Demo Parser]
    F --> G
    G --> H[Deterministic Arithmetic & Missing-Field Validator]
    H --> I[User Review & Manual Correction UI]
    I --> J[Deterministic Python Tax Engine<br/>Slabs, 87A, Marginal Relief, HRA, Surcharge, Cess]
    J --> K[Regime Comparison, TDS Projection & 1-Page PDF]
```

---

## Application Screenshots

> Captured locally from the running Next.js + FastAPI application using Playwright.

### Landing Page & Developer Branding
![TaxSaathi Landing Page](docs/screenshots/landing.png)

### Interactive Tax Dashboard (Synthetic Demo Mode)
![TaxSaathi Dashboard](docs/screenshots/dashboard.png)

### Old vs New Regime Comparison
![Old vs New Regime Comparison](docs/screenshots/compare.png)

### What-if Tax Simulator
![Tax What-if Simulator](docs/screenshots/simulator.png)

### AIS Reconciliation
![AIS Reconciliation](docs/screenshots/ais.png)

---

## Project Folder Structure

```text
TaxSaathi/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── docs/
│   └── screenshots/
│       ├── landing.png
│       ├── dashboard.png
│       ├── compare.png
│       ├── simulator.png
│       └── ais.png
├── backend/
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/0001_initial_schema.py
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/          # auth, documents, tax, ais, deadlines, reports, profile, health
│   │   ├── core/                # config, database, developer branding, security
│   │   ├── extraction/          # pipeline, ocr fallback, llm_client, validators
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── services/            # demo_data, ais_reconciler, report_generator
│   │   └── tax_engine/          # rules/fy_2026_27.py, rules/fy_2025_26.py, calculator, hra, tds, simulator
│   ├── tests/                   # Pytest unit & FastAPI integration tests
│   ├── Procfile
│   ├── render.yaml
│   ├── pyproject.toml
│   └── requirements.txt
└── frontend/
    ├── e2e/                     # Playwright E2E tests
    ├── src/
    │   ├── app/                 # All 16 Next.js App Router pages
    │   ├── components/          # UI primitives, layout, footer, Recharts visualizations
    │   ├── config/developer.ts  # Centralized developer branding config
    │   ├── lib/                 # API client, INR formatter, TypeScript types
    │   └── tests/               # Vitest unit tests
    ├── next.config.ts
    ├── package.json
    ├── playwright.config.ts
    ├── vercel.json
    └── vitest.config.ts
```

---

## Installation & Local Setup

### 1. Backend Setup (FastAPI + SQLite/PostgreSQL)

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

> **Note:** On local startup, if `DATABASE_URL` is left at its default SQLite URL, TaxSaathi automatically creates `taxsaathi.db` and seeds synthetic demo data. For PostgreSQL, update `DATABASE_URL` in `backend/.env` and run `alembic upgrade head`.

### 2. Frontend Setup (Next.js App Router)

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `APP_ENV` | Runtime environment | `development` / `production` |
| `SECRET_KEY` | JWT signing secret | Strong random string |
| `DATABASE_URL` | PostgreSQL or SQLite URI | `sqlite:///./taxsaathi.db` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:3000` |
| `UPLOAD_DIR` | Private local directory for uploads | `./uploads` |
| `MAX_UPLOAD_SIZE_MB` | Maximum document upload size | `10` |
| `UPLOAD_EXPIRY_HOURS` | Auto-expiry window for uploaded files | `24` |
| `AI_PROVIDER` | `demo` (zero-key) or `openai` | `demo` |
| `AI_API_KEY` | Optional LLM API key | `""` |

### Frontend (`frontend/.env.local`)

| Variable | Description | Default |
| :--- | :--- | :--- |
| `NEXT_PUBLIC_API_URL` | FastAPI base URL | `http://127.0.0.1:8000/api/v1` |
| `NEXT_PUBLIC_APP_NAME` | Application display name | `TaxSaathi` |

---

## Key API Endpoints

- `GET /api/v1/health` — API health, DB backend, and OCR/AI provider status
- `GET /api/v1/developer` — Centralized developer branding metadata
- `GET /api/v1/demo/dashboard` — Synthetic demo dashboard snapshot
- `POST /api/v1/auth/register` | `POST /api/v1/auth/login` | `POST /api/v1/auth/demo-login`
- `GET /api/v1/tax/rules?financial_year=FY%202026-27` — Verified tax rules, effective dates, and source URLs
- `POST /api/v1/tax/calculate` — Deterministic Old vs New regime calculation
- `POST /api/v1/tax/hra` — Section 10(13A) HRA exemption calculation
- `POST /api/v1/tax/simulate` — What-if deduction impact & savings suggestions
- `POST /api/v1/tax/tds-projection` — 12-month Apr–Mar TDS schedule
- `POST /api/v1/documents/upload` — Upload Form 16 / payslip & run extraction pipeline
- `PUT /api/v1/documents/{id}/review` — Save manual corrections & re-validate
- `DELETE /api/v1/documents/{id}` — Delete an uploaded file and extracted record
- `GET /api/v1/ais` | `POST /api/v1/ais/records` | `POST /api/v1/ais/import`
- `POST /api/v1/reports/one-page-pdf` — Generate downloadable A4 PDF tax summary
- `DELETE /api/v1/profile/data` — Permanently delete all user documents, AIS rows & history

---

## Testing

```bash
# Backend unit & API integration tests
cd backend
.venv\Scripts\pytest -v

# Frontend unit tests & TypeScript check
cd frontend
npm test
npx tsc --noEmit

# Frontend E2E tests (with backend & frontend servers running)
npm run test:e2e
```

---

## Security & Privacy

- **Strict File Validation:** Extension allowlist (`.pdf`, `.png`, `.jpg`, `.jpeg`), 10 MB size cap, MIME check, and magic-byte verification.
- **Non-Public Storage & Auto-Expiry:** Uploaded documents are stored outside public routes under randomized filenames and automatically purged after the configured retention window.
- **No Real Personal Documents:** All demo fixtures and test PDFs are 100% synthetic.
- **Explicit Disclaimer:** TaxSaathi provides deterministic tax planning estimates and is not a substitute for formal Chartered Accountant (CA) advice or official Income Tax Portal filing.

---

## Future Enhancements

- Capital gains (STCG u/s 111A / LTCG u/s 112A) dedicated schedule support
- Multi-employer Form 16 consolidation for mid-year job switches
- Exportable ITR-1 / ITR-2 pre-check checklist JSON

---

## Developer & Contact Support

- **Developer Name:** Prashant Kumar
- **Role:** Original Developer & Software Architect
- **Email:** [developer.prashant.kumar@gmail.com](mailto:developer.prashant.kumar@gmail.com)
- **Mobile:** [+91 8102985206](tel:+918102985206)
- **Repository:** [https://github.com/prashantkumardeveloper/TaxSaathi](https://github.com/prashantkumardeveloper/TaxSaathi)
