# Assignment Draft - Agentic JSO

## Quick Links

- GitHub Repository: [Career-Agent](https://github.com/ARYAN2302/Career-Agent)
- Live Frontend Demo: [jso-agent.vercel.app](https://jso-agent.vercel.app)
- Live Backend API: [backend-tan-rho-90.vercel.app](https://backend-tan-rho-90.vercel.app)
- Backend Health Check: [GET /health](https://backend-tan-rho-90.vercel.app/health)
- Agent Runtime Status: [GET /api/v1/agent/status](https://backend-tan-rho-90.vercel.app/api/v1/agent/status)

## Part A - Core Questions

### Section 1 - Why Agentic JSO

1. Why does the JSO platform require AI agents in Phase-2?

JSO Phase-1 gives CV scores and recommendations, but users still struggle to convert those insights into action. Phase-2 needs AI agents to convert static scoring into adaptive execution support. An agent can continuously analyze profile quality, suggest improvement priorities, and generate transparent action plans based on changing job-market context.

2. What inefficiencies exist in the current Phase-1 system?

- Recommendations are generic and not personalized to target role.
- Users do not get a clear sequence of next actions.
- HR consultants spend too much manual time on repetitive coaching advice.
- No consistent explainability trail for why a score changed.
- Weak feedback loop between profile improvements and dashboard outcomes.

3. How can AI agents improve user experience and platform efficiency?

- Convert score outputs into role-specific 30/60/90 day action plans.
- Provide explainable rationale for each recommendation.
- Reduce consultant effort by pre-generating intervention suggestions.
- Track candidate readiness trends at dashboard level.
- Enable faster and more consistent profile optimization across users.

### Section 2 - Agent Design

1. What type of AI agent should be built?

A `Career Portfolio Intelligence Agent (CPIA)` focused on user profile improvement and readiness forecasting.

2. What tasks will this agent automate?

- CV quality analysis and structured improvement actions.
- Job-search strategy quality scoring.
- GitHub/Bitbucket project quality assessment.
- Skill-gap detection against target role.
- Action roadmap generation with measurable milestones.

3. How will the agent interact with the existing dashboard?

The agent is exposed through API endpoints and dashboard widgets:
- User dashboard: personal scores, missing skills, roadmap.
- HR consultant dashboard: intervention queue and candidate readiness labels.
- Super admin dashboard: trend and fairness analytics.
- Licensing dashboard: usage, limits, and compliance logs.

### Section 3 - Problem Solving

1. What specific problem does this agent solve?

Users know their score but do not know what to do next. CPIA turns abstract scores into specific, auditable improvement plans that increase interview conversion probability.

2. Real scenario

A user with CV score 58 and skill-gap score 46 applies to AI Engineer roles but receives no callbacks. CPIA identifies missing skills (`llm evaluation`, `system design`, `testing depth`) and provides a three-phase plan. After 4-6 weeks of implementation, profile quality and relevance improve, increasing shortlist probability.

### Section 4 - Dashboard Integration

A. User Dashboard example:
- Displays 4 scorecards (CV, job-search, project quality, skill-gap), missing skills, and 90-day roadmap.

B. HR Consultant Dashboard example:
- Shows candidates with low readiness and suggested intervention templates for priority coaching.

C. Super Admin Dashboard example:
- Aggregates anonymized trend metrics to monitor recommendation quality and fairness drift.

D. Licensing Dashboard example:
- Tracks per-tenant usage volume, feature access, and compliance events.

### Section 5 - Technical Architecture

Selected stack for prototype and roadmap:
- Frontend: Next.js + React
- Backend: Python FastAPI service
- AI model: Gemini 2.0 Flash
- Hosting: Vercel
- Optional expansion: Supabase (persistence), AWS S3 (artifact store), GCP/Azure model alternatives

High-level flow:
1. User submits profile context
2. Deterministic scorer computes baseline scores
3. LLM layer generates explainable roadmap and governance-aware outputs
4. API returns structured JSON for dashboard rendering and audit logging

### Section 6 - Integration With Phase-1 Stack

Current stack alignment:
- Next.js/React: native integration through shared frontend components
- Node.js: existing services can integrate through HTTP/webhook contracts with FastAPI backend
- Supabase: candidate history and score snapshots
- AWS S3 / Google Cloud: storage and analytics interoperability
- Vercel: production deployment path

Proposed APIs and events:
- `POST /api/v1/analyze` for profile analysis
- `GET /api/v1/hr/queue` for HR intervention prioritization
- `GET /api/v1/admin/metrics` for platform analytics
- `GET /api/v1/licensing/usage` for tenant usage and license operations
- Event: `profile.updated` triggers recalculation
- Event: `analysis.generated` writes audit record and dashboard updates

Data flow:
- Dashboard form input -> API -> heuristic scoring -> LLM enrichment -> structured response -> UI rendering and optional persistence

MCP/APA security protocol stance:
- Model context constrained to necessary fields only
- Explicit reason trace in every response
- No hidden scoring decisions
- PII minimization and tenant-safe access boundaries

### Section 7 - Timeline

- Architecture design: 1 week
- Agent development: 2-3 weeks
- QA and governance validation: 1 week
- Deployment and rollout: 1 week
- Total: 5-6 weeks

## Part B - Main Task Execution

### Career Portfolio Intelligence Agent (CPIA)

Dashboard Focus: User Dashboard

Problem:
Users receive CV and job-search scores but struggle to interpret and improve profile quality in a systematic way.

Task Execution Design:
CPIA analyzes:
- CV score signals
- Job-search score signals
- GitHub/Bitbucket project quality indicators
- Skill gaps against target role

Output generated by agent:
- Explainable score breakdown (4 dimensions + overall)
- Strengths and risk areas
- Missing skills list
- 3-phase improvement roadmap with timeline and outcomes
- Dashboard and governance signals for platform stakeholders

Prototype status:
- Built as a live web app with chat-style intelligence panel: [Frontend](https://jso-agent.vercel.app)
- Deployed as split services on Vercel: [Frontend](https://jso-agent.vercel.app) + [Backend](https://backend-tan-rho-90.vercel.app)
- Uses Gemini with deterministic fallback scoring

## Part C - Governance Pillars Mapping

Governance:
- Every recommendation includes reason trace and confidence level.
- Scoring logic is explicit and auditable.

Workers:
- AI supports HR consultants with recommendations, not replacement decisions.
- Avoids productivity pressure by framing suggestions as coaching support.

Community:
- Encourages inclusive language and fair opportunity pathways.
- Recommends skill uplift for underserved candidates.

Environment:
- Uses deterministic pre-scoring to reduce model calls and compute waste.
- Supports lightweight architecture and efficient API usage.

Customers:
- Sensitive profile data is minimized in processing.
- Prototype avoids unnecessary long-term raw CV storage.

Sustainability:
- Roadmap targets durable career growth, not short-term score manipulation.
- Supports fair hiring ecosystem through transparent recommendations.

## Optional Additional Ideas

1. Interview Simulation Agent for role-specific mock interviews and readiness scoring.
2. Consultant Copilot Agent for faster candidate triage and personalized coaching prompts.
3. Fairness Monitoring Agent for bias detection and policy alerts across recommendations.
