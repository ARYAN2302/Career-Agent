# Requirement Matrix

## Part A Coverage

| Assignment Requirement | Where Covered | Status |
|---|---|---|
| Section 1: Why Agentic JSO | `docs/assignment-draft.md` Section 1 | Done |
| Section 2: Agent Design | `docs/assignment-draft.md` Section 2 | Done |
| Section 3: Problem Solving + Scenario | `docs/assignment-draft.md` Section 3 | Done |
| Section 4: 4 Dashboard Integration | `docs/assignment-draft.md` Section 4, `src/app/page.tsx` | Done |
| Section 5: Technical Architecture | `docs/assignment-draft.md` Section 5, `docs/architecture.md` | Done |
| Section 6: Integration with Phase-1 Stack | `docs/assignment-draft.md` Section 6 | Done |
| Section 7: Timeline Estimate | `docs/assignment-draft.md` Section 7 | Done |

## Part B Coverage

| Requirement | Where Covered | Status |
|---|---|---|
| Agent for Career Portfolio Intelligence | `backend/app/runtime.py`, `backend/app/service.py` | Done |
| Analyze CV score | `backend/app/scoring.py` (`cv_score`) | Done |
| Analyze job-search score | `backend/app/scoring.py` (`job_search_score`) | Done |
| Analyze GitHub/Bitbucket project quality | `backend/app/scoring.py` (`project_quality_score`) | Done |
| Analyze skill gaps | `backend/app/scoring.py` (`skill_gap_score`) | Done |
| Generate improvement strategies | `backend/app/service.py` + model output + fallback roadmap | Done |
| User dashboard implementation | `src/app/page.tsx` | Done |

## Part C Pillars Coverage

| Pillar | Implementation/Documentation Reference | Status |
|---|---|---|
| Governance | `backend/app/runtime.py` policy guardrails, `src/components/AuditPanel.tsx` | Done |
| Workers | `docs/assignment-draft.md` Part C Workers section | Done |
| Community | `docs/assignment-draft.md` Part C Community section | Done |
| Environment | deterministic scoring + fallback in `backend/app/scoring.py` and `backend/app/runtime.py` | Done |
| Customers | data minimization narrative in `docs/assignment-draft.md` + audit trace | Done |
| Sustainability | roadmap strategy in service/runtime + `docs/assignment-draft.md` | Done |

## Bonus Prototype Evidence

| Bonus Element | Location | Status |
|---|---|---|
| Live runnable full-stack prototype | `README.md` run instructions | Done |
| Multi-dashboard support | `src/app/page.tsx` tabs + backend endpoints | Done |
| Explainability and auditability | `audit.rationale`, `agent_trace`, `AuditPanel` UI | Done |
| Agentic runtime (planner/tools/memory/reflection) | `backend/app/runtime.py` | Done |

## Known External Dependencies

| Dependency | Current State | Impact |
|---|---|---|
| Gemini provider quota/model availability | Current key/model path currently returns `429` for `gemini-2.0-flash` | Agent auto-falls back to deterministic mode and still returns complete output |
| Vercel auth token in local CLI | Resolved, authenticated and deployed | Live frontend and backend URLs are available |
