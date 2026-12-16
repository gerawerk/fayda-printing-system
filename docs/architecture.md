# Architecture & Missing Official Fayda Specifications

## 1. Architecture Overview
- **Frontend (`frontend/`)**: Next.js (App Router, TypeScript, Tailwind CSS, Shadcn/UI, React Hook Form, Zod). Handles PDF upload, validation feedback, `SAMPLE` preview, print calibration, and non-PII job history.
- **Backend (`backend/`)**: FastAPI + Pydantic v2 + PyMuPDF + Pillow + ReportLab. Performs in-memory PDF inspection, Ethiopian/Gregorian date conversion, adapter-based Fayda mapping, CR80/A4 PDF rendering, and non-PII audit/job persistence in PostgreSQL.
- **Adapters (`backend/app/adapters/`)**: Isolates all official Fayda-specific logic (`FaydaDocumentAdapter`, `FaydaAssetAdapter`, `FaydaTemplateAdapter`) so the core engine remains specification-agnostic.

## 2. Missing Official Fayda Specifications (Pending Approval)
Before implementing official production mapping/rendering in Phase 8, the following must be obtained from NIDP / authorized Fayda documentation:
1. Official e-Fayda A4 PDF structure & exact field-extraction mapping (Amharic/English names, DOBs, Sex, Phone, Region, Zone/Sub-city, Woreda/Kebele, FIN, FCN).
2. Exact CR80 front/back `(x, y, width, height)` coordinates, margins, and alignment rules.
3. Official typography rules (font families, sizes, weights, colors, truncation/wrapping).
4. Approved portrait extraction/cropping rules and official QR workflow (verbatim extraction vs. authorized verification/generation).
5. Official approved background templates and security-feature zones.
6. Official card expiration / issue-date rules (if applicable).
