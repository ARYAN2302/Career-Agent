# Architecture and Workflow Diagrams

## 1) System Architecture

```mermaid
graph TD
  U[User Dashboard UI - Next.js] -->|POST /api/v1/analyze| A[FastAPI Backend]
  U -->|GET /api/v1/hr/queue| A
  U -->|GET /api/v1/admin/metrics| A
  U -->|GET /api/v1/licensing/usage| A
  U -->|GET /api/v1/admin/events| A

  A --> R[AgentRuntime]
  R --> S[Deterministic Scoring Engine]
  R --> M[Memory Retrieval Layer]
  R --> T[Tool Execution Layer]
  R --> P[Policy Guardrails]
  R --> G[Gemini API]

  A --> DB[(SQLite: analyses + events)]
  A --> U
```

## 2) Agent Runtime Sequence

```mermaid
sequenceDiagram
  participant UI as Frontend UI
  participant API as FastAPI
  participant RT as AgentRuntime
  participant DB as SQLite
  participant LLM as Gemini

  UI->>API: POST /api/v1/analyze
  API->>DB: log profile.updated
  API->>RT: run(payload)

  RT->>DB: load recent candidate memory
  RT->>DB: load tenant baseline

  loop up to max_iterations
    RT->>RT: build plan
    RT->>RT: execute tools
    RT->>RT: score tool confidence
    RT->>RT: reflect and revise
  end

  RT->>LLM: synthesize final strategy (if available)
  LLM-->>RT: structured JSON (or fail)
  RT->>RT: enforce policy
  RT-->>API: analysis + agent_trace

  API->>DB: store analysis
  API->>DB: log analysis.generated
  API-->>UI: AnalysisResponse
```
