from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


ConfidenceLevel = Literal["low", "medium", "high"]


class AnalysisInput(BaseModel):
    candidate_name: str = Field(default="Candidate", min_length=1, max_length=120)
    target_role: str = Field(..., min_length=2, max_length=120)
    cv_text: str = Field(..., min_length=30)
    job_search_summary: str = Field(..., min_length=20)
    github_url: HttpUrl | None = None
    declared_skills: str = Field(..., min_length=3)
    tenant_id: str = Field(default="default", min_length=1, max_length=80)


class ScoreBreakdown(BaseModel):
    cv_score: int
    job_search_score: int
    project_quality_score: int
    skill_gap_score: int
    overall_score: int


class RoadmapPhase(BaseModel):
    phase: str
    timeline: str
    actions: list[str]
    expected_outcome: str


class DashboardSignals(BaseModel):
    user_dashboard: str
    hr_consultant_dashboard: str
    super_admin_dashboard: str
    licensing_dashboard: str


class GovernanceSignals(BaseModel):
    transparency: str
    workers: str
    community: str
    environment: str
    customers: str
    sustainability: str


class AnalysisAudit(BaseModel):
    generated_at: datetime
    model: str
    confidence: ConfidenceLevel
    rationale: list[str]


class AgentIteration(BaseModel):
    iteration_index: int
    plan_steps: list[str]
    reflection_notes: list[str]
    avg_confidence: float


class AgentTrace(BaseModel):
    plan_steps: list[str]
    tools_used: list[str]
    memory_summary: dict[str, int]
    policy_notes: list[str]
    model_fallback: bool
    tool_confidence: dict[str, float]
    reflection_summary: list[str]
    iterations: list[AgentIteration]


class AnalysisResponse(BaseModel):
    analysis_id: int
    scores: ScoreBreakdown
    strengths: list[str]
    weaknesses: list[str]
    missing_skills: list[str]
    roadmap: list[RoadmapPhase]
    dashboard_signals: DashboardSignals
    governance: GovernanceSignals
    audit: AnalysisAudit
    agent_trace: AgentTrace


class HRCandidateItem(BaseModel):
    analysis_id: int
    tenant_id: str
    candidate_name: str
    target_role: str
    overall_score: int
    risk_level: Literal["high", "medium", "low"]
    consultant_action: str
    generated_at: datetime


class HRQueueResponse(BaseModel):
    items: list[HRCandidateItem]


class AdminMetricsResponse(BaseModel):
    total_analyses: int
    unique_candidates: int
    avg_overall_score: float
    avg_cv_score: float
    avg_job_search_score: float
    avg_project_quality_score: float
    avg_skill_gap_score: float
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int


class LicensingUsageResponse(BaseModel):
    tenant_id: str
    request_count: int
    analysis_count: int
    last_activity_at: datetime | None


class EventLogItem(BaseModel):
    event_id: int
    event_type: str
    tenant_id: str
    candidate_name: str
    created_at: datetime
    details: str


class EventLogResponse(BaseModel):
    items: list[EventLogItem]
