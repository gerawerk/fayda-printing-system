# Fayda Authorized PDF-to-CR80 Printing Integration System

Production-ready modular web application for inspecting e-Fayda printable PDFs and supporting authorized CR80 PVC card printing.

> **Compliance Notice:** Official Fayda card layouts, field positions, QR workflows, security layers, and expiration rules are isolated behind adapter interfaces (`backend/app/adapters/base.py`) and are not implemented until officially approved specifications and templates are provided. Until then, the system operates in `SAMPLE` mode.

## Quick Start (Docker Compose)

1. Copy environment variables:
   ```bash
   cp .env.example .env
   ```
2. Start PostgreSQL, FastAPI backend, and Next.js frontend:
   ```bash
   docker compose up --build
   ```
3. Verify endpoints:
   - Frontend: `http://localhost:3000`
   - Backend API docs: `http://localhost:8000/docs`
   - Health check: `http://localhost:8000/api/v1/health`
   - Readiness check: `http://localhost:8000/api/v1/ready`

## Local Development

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Run backend tests:
```bash
cd backend
pytest
```

### Frontend
```bash
cd frontend
pnpm install
pnpm dev
```
