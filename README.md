# BANKSHIELD — Proactive Banking Domain Threat Intelligence

**Detect Early. Defend Before Damage.**

BANKSHIELD is an early-warning, prioritization, and analyst-investigation platform for detecting potential bank-domain impersonation globally. See [PRD.md](PRD.md) for the full specification.

## Architecture (Locked MVP Baseline)
- **Backend API:** Python + FastAPI Modular Monolith (`backend/app/`)
- **Async Processing:** Celery + Redis (`backend/app/workers/`)
- **System of Record:** PostgreSQL (`backend/app/models.py`)
- **Detection & Intel:** IDNA/Punycode normalization, RapidFuzz lexical similarity, RDAP/DNS/CT adapters, isolated Playwright + OpenCV visual worker (`backend/Dockerfile.visual`), NetworkX relationship graph
- **Frontend:** React + Vite Investigation Dashboard (`frontend/`)
- **Packaging:** `docker-compose.yml`

## Quick Start (Docker Compose)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend Dashboard: `http://localhost:5173`
- FastAPI Docs: `http://localhost:8000/docs`

## Local Development & Tests
```bash
# Backend tests
backend\.venv\Scripts\python.exe -m pytest backend\tests -v

# Frontend build
cd frontend && npm install && npm run build
```
