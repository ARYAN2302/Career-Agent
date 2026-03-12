# CPIA Architecture Notes

## Objective
Build an explainable `Career Portfolio Intelligence Agent` that improves career profile quality and integrates with JSO dashboards.

## System Components

1. Web Client (Next.js + React)
- Candidate form inputs
- Scorecards and roadmap visualization
- Transparency panel for rationale and governance mapping

2. Python Backend API (FastAPI)
- Input validation
- Deterministic heuristic score engine
- Gemini enrichment for roadmap and governance-aware recommendations
- Structured JSON output contract
- AgentRuntime execution trace (`agent_trace`) for each analysis response
- Role-specific endpoints:
  - `POST /api/v1/analyze`
  - `GET /api/v1/agent/status`
  - `GET /api/v1/hr/queue`
  - `GET /api/v1/admin/metrics`
  - `GET /api/v1/licensing/usage`
  - `GET /api/v1/admin/events`

3. Scoring Engine (`backend/app/scoring.py`)
- CV score
- Job search score
- Project quality score
- Skill gap score
- Weighted overall score

4. Prompt Layer (`backend/app/prompting.py`)
- Enforces strict JSON output
- Embeds governance constraints and dashboard mappings

5. Persistence and Audit Layer (`backend/app/store.py`)
- Timestamp
- Model source
- Confidence label
- Reason trace
- Event logs (`profile.updated`, `analysis.generated`)
- Tenant usage tracking for licensing dashboard

## Data Flow

1. User submits profile context.
2. FastAPI computes deterministic baseline assessment.
3. LLM enriches with roadmap and policy-aware interpretation.
4. Backend stores analysis and event records in SQLite.
5. Frontend loads User/HR/Admin/Licensing views from dedicated endpoints.

## Dashboard Mapping

- User Dashboard:
  - Direct personal analysis and improvement actions.
- HR Consultant Dashboard:
  - Coaching intervention cues and candidate readiness context.
- Super Admin Dashboard:
  - Aggregated recommendation quality and fairness trends.
- Licensing Dashboard:
  - Usage and compliance observability.

## Security and Governance Posture

- Input minimization: only required profile fields are processed.
- Explainability-first output: rationale trace returned with confidence.
- Human-in-the-loop: no autonomous hiring decisions.
- Environment-aware design: deterministic scoring reduces unnecessary model calls.

## Extension Path

- Persist analysis snapshots in Supabase.
- Add GitHub API ingestion for richer project quality analysis.
- Add role-based access and tenant isolation.
- Add fairness drift monitoring job for admin insights.
