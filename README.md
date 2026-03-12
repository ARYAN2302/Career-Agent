# Career Portfolio Intelligence Agent (CPIA)

JSO Phase-2 prototype for Part B: `Career Portfolio Intelligence Agent Dashboard`.

This is now a full multi-component system with:
- Python FastAPI backend (core logic, persistence, events, role endpoints)
- Next.js frontend (multi-dashboard UI)
- SQLite storage for analyses and event logs
- Gemini-backed enrichment with deterministic fallback

Core analysis includes:
- CV score signals
- Job-search strategy quality
- GitHub/Bitbucket project quality indicators
- Skill gaps against target role

## Tech Stack

- Backend: Python 3.12, FastAPI, httpx, SQLite
- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS 4
- AI model: Gemini 2.0 Flash (optional, fallback supported)
- Deploy target: Vercel (frontend) + Python service host (backend)

## Local Setup

1. Install frontend dependencies:

```bash
npm install
```

2. Configure frontend env:

```bash
cp .env.example .env.local
```

3. Configure backend env:

```bash
cp backend/.env.example backend/.env
```

Set `GEMINI_API_KEY` in `backend/.env`.

4. Install backend dependencies in the project venv:

```bash
./.venv/bin/python -m pip install -r backend/requirements.txt
```

5. Run backend:

```bash
npm run dev:backend
```

6. Run frontend:

```bash
npm run dev:frontend
```

7. Open `http://localhost:3000`.

## Validation

```bash
npm run lint
npm run build
npm run check:backend
```

## Key Files

- `backend/app/main.py` - FastAPI routes and orchestration
- `backend/app/service.py` - analysis generation and model integration
- `backend/app/runtime.py` - planner, tool execution, memory retrieval, and policy guardrails
- `backend/app/scoring.py` - deterministic scoring engine
- `backend/app/store.py` - SQLite persistence and dashboard queries
- `backend/app/models.py` - Pydantic API contracts
- `src/app/page.tsx` - multi-dashboard frontend (User/HR/Admin/Licensing)
- `docs/assignment-draft.md` - Part A/B/C draft answers
- `docs/architecture.md` - architecture notes
- `docs/demo-script.md` - live demo flow

## API Endpoints

- `POST /api/v1/analyze` - user analysis generation
- `GET /api/v1/agent/status` - runtime status (planner, tools, memory, fallback mode)
- `GET /api/v1/hr/queue` - HR consultant queue
- `GET /api/v1/admin/metrics` - super admin analytics
- `GET /api/v1/licensing/usage` - tenant licensing view
- `GET /api/v1/admin/events` - audit/event logs

`POST /api/v1/analyze` includes an `agent_trace` object with:
- planner steps executed
- tool list used in the run
- memory retrieval summary
- policy notes
- fallback status (model vs heuristic mode)

## Deployment

Frontend (Vercel):
1. Push repository to GitHub.
2. Import project in Vercel.
3. Set `NEXT_PUBLIC_API_BASE_URL` to your backend URL.
4. Deploy.

Backend:
- Deploy FastAPI service to your preferred host (Render, Railway, Fly, VM, or container).
- Provide env vars from `backend/.env.example`.
- Expose port 8000 (or configured port) and update frontend base URL.

Optional CLI path:

```bash
npx vercel
npx vercel --prod
```
