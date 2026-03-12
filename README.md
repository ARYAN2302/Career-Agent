# Career Portfolio Intelligence Agent (CPIA)

Full-stack JSO Phase-2 prototype that converts profile scores into explainable action plans.

## Live Deployment

- Frontend: `https://jso-agent.vercel.app`
- Backend: `https://backend-tan-rho-90.vercel.app`

## What This System Does

- Analyzes CV quality, job-search quality, project quality, and skill gaps.
- Generates structured, explainable recommendations and a phased roadmap.
- Exposes role-based views for User, HR Consultant, Super Admin, and Licensing.
- Persists analysis history and audit events in SQLite.
- Uses Gemini with deterministic fallback behavior when needed.

## Stack

- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS 4
- Backend: Python 3.12, FastAPI, httpx
- Persistence: SQLite
- AI: Gemini (`GEMINI_MODEL` + fallback chain)
- Hosting: Vercel (frontend) + Vercel Python backend

## Project Structure

- `src/app/page.tsx`: main multi-dashboard UI and analysis flow
- `backend/app/main.py`: FastAPI app, routes, CORS, bootstrapping
- `backend/app/runtime.py`: planner, tool execution, memory retrieval, reflection loop
- `backend/app/service.py`: orchestration and API response shaping
- `backend/app/scoring.py`: deterministic scoring engine
- `backend/app/store.py`: SQLite schema, read/write, analytics queries
- `backend/app/models.py`: API request/response contracts
- `scripts/run_e2e_tests.py`: production E2E checks
- `docs/assignment-draft.md`: assignment write-up draft

## Local Development

### 1. Install frontend dependencies

```bash
npm install
```

### 2. Prepare frontend env

```bash
cp .env.example .env.local
```

### 3. Prepare backend env

```bash
cp backend/.env.example backend/.env
```

Update `backend/.env` with your real `GEMINI_API_KEY`.

### 4. Ensure Python environment is ready

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r backend/requirements.txt
```

### 5. Start backend

```bash
npm run dev:backend
```

### 6. Start frontend (new terminal)

```bash
npm run dev:frontend
```

Open `http://localhost:3000`.

## Environment Variables

Frontend (`.env.local`):

- `NEXT_PUBLIC_API_BASE_URL`: backend URL (example `http://localhost:8000`)

Backend (`backend/.env`):

- `GEMINI_API_KEY`: Gemini API key
- `GEMINI_MODEL`: primary model (default `gemini-2.0-flash`)
- `GEMINI_FALLBACK_MODELS`: comma-separated fallback models
- `CPIA_DB_PATH`: SQLite file path
- `FRONTEND_ORIGIN`: allowed CORS origin

## API Endpoints

- `POST /api/v1/analyze`: generate user analysis
- `GET /api/v1/agent/status`: runtime status and fallback mode
- `GET /api/v1/hr/queue`: HR intervention queue
- `GET /api/v1/admin/metrics`: aggregated admin metrics
- `GET /api/v1/licensing/usage`: per-tenant usage summary
- `GET /api/v1/admin/events`: audit and event logs
- `GET /health`: health check

`POST /api/v1/analyze` includes `agent_trace` with planner steps, tools used, memory summary, policy notes, and fallback signals.

## Validation

```bash
npm run lint
npm run build
npm run check:backend
```

Production E2E script:

```bash
./.venv/bin/python scripts/run_e2e_tests.py
```

## Deployment Notes

- Frontend is configured as a standard Next.js Vercel project.
- Backend is configured as a Vercel Python project via `backend/vercel.json`.
- For serverless backend writes, use a writable DB path like `/tmp/cpia.db` in production.
- Set frontend `NEXT_PUBLIC_API_BASE_URL` to the deployed backend URL.

## Assignment Docs

- `docs/assignment-draft.md`
- `docs/architecture.md`
- `docs/demo-script.md`
- `docs/requirement-matrix.md`
- `docs/final-submission-checklist.md`
