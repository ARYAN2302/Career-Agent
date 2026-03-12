from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    AdminMetricsResponse,
    AnalysisInput,
    AnalysisResponse,
    EventLogResponse,
    HRQueueResponse,
    LicensingUsageResponse,
)
from .service import AnalysisService
from .store import SQLiteStore

BACKEND_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_ROOT / ".env")
load_dotenv()

app = FastAPI(title="Career Portfolio Intelligence API", version="1.0.0")

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = SQLiteStore(db_path=os.getenv("CPIA_DB_PATH", "backend/data/cpia.db"))
service = AnalysisService(model_name=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"), store=store)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "cpia-python-backend"}


@app.get("/api/v1/agent/status")
def agent_status() -> dict[str, object]:
    runtime = service._get_runtime()
    baseline = store.admin_metrics()
    return {
        "agent": "cpia-runtime",
        "planner": "enabled",
        "iterative_reflection_cycle": "enabled",
        "max_iterations": runtime.max_iterations,
        "memory": "enabled",
        "policy_guardrails": "enabled",
        "tools": sorted(list(runtime.tools.keys()) + ["historical_pattern_check"]),
        "model": service.model_name,
        "model_fallback_mode": not bool(service.api_key),
        "records": {
            "total_analyses": baseline.get("total_analyses", 0),
            "unique_candidates": baseline.get("unique_candidates", 0),
        },
    }


@app.post("/api/v1/analyze", response_model=AnalysisResponse)
async def analyze(payload: AnalysisInput) -> AnalysisResponse:
    store.log_event(
        event_type="profile.updated",
        tenant_id=payload.tenant_id,
        candidate_name=payload.candidate_name,
        details=f"Target role: {payload.target_role}",
    )

    provisional_response = await service.analyze(payload, analysis_id=0)
    analysis_dict = provisional_response.model_dump(mode="json")

    analysis_id = store.insert_analysis(
        tenant_id=payload.tenant_id,
        candidate_name=payload.candidate_name,
        target_role=payload.target_role,
        cv_score=provisional_response.scores.cv_score,
        job_search_score=provisional_response.scores.job_search_score,
        project_quality_score=provisional_response.scores.project_quality_score,
        skill_gap_score=provisional_response.scores.skill_gap_score,
        overall_score=provisional_response.scores.overall_score,
        confidence=provisional_response.audit.confidence,
        model=provisional_response.audit.model,
        payload_json=payload.model_dump(mode="json"),
        response_json=analysis_dict,
    )

    store.log_event(
        event_type="analysis.generated",
        tenant_id=payload.tenant_id,
        candidate_name=payload.candidate_name,
        details=f"Analysis {analysis_id} generated with overall score {provisional_response.scores.overall_score}",
    )

    final_response = provisional_response.model_copy(update={"analysis_id": analysis_id})
    return final_response


@app.get("/api/v1/hr/queue", response_model=HRQueueResponse)
def hr_queue(limit: int = Query(default=10, ge=1, le=50)) -> HRQueueResponse:
    return HRQueueResponse(items=store.hr_queue(limit=limit))


@app.get("/api/v1/admin/metrics", response_model=AdminMetricsResponse)
def admin_metrics() -> AdminMetricsResponse:
    return AdminMetricsResponse(**store.admin_metrics())


@app.get("/api/v1/licensing/usage", response_model=LicensingUsageResponse)
def licensing_usage(tenant_id: str = Query(default="default")) -> LicensingUsageResponse:
    return LicensingUsageResponse(**store.licensing_usage(tenant_id=tenant_id))


@app.get("/api/v1/admin/events", response_model=EventLogResponse)
def admin_events(limit: int = Query(default=20, ge=1, le=200)) -> EventLogResponse:
    return EventLogResponse(items=store.list_events(limit=limit))
