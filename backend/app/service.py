from __future__ import annotations

import os
from datetime import datetime

from .models import (
    AgentTrace,
    AnalysisAudit,
    AnalysisInput,
    AnalysisResponse,
    DashboardSignals,
    GovernanceSignals,
    RoadmapPhase,
)
from .runtime import AgentRuntime
from .store import SQLiteStore

FALLBACK_DASHBOARD_SIGNALS = DashboardSignals(
    user_dashboard="Shows score deltas, targeted actions, and weekly milestones for profile improvement.",
    hr_consultant_dashboard="Highlights candidate readiness and intervention points for coaching.",
    super_admin_dashboard="Aggregates anonymized trend metrics to monitor fairness and system quality.",
    licensing_dashboard="Tracks feature usage and compliance events per licensed organization.",
)

FALLBACK_GOVERNANCE = GovernanceSignals(
    transparency="Every recommendation includes visible reasoning and source signals.",
    workers="Agent supports consultants and candidates without replacing human decision-making.",
    community="Recommendations avoid exclusionary language and promote inclusive skill pathways.",
    environment="Uses lightweight scoring defaults to reduce unnecessary model calls.",
    customers="No raw CV data is persisted beyond controlled platform storage.",
    sustainability="Roadmaps focus on long-term employability instead of short-term score gaming.",
)


class AnalysisService:
    def __init__(self, model_name: str = "gemini-2.0-flash", store: SQLiteStore | None = None) -> None:
        self.model_name = model_name
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.store = store
        self.runtime: AgentRuntime | None = None

    def _get_runtime(self) -> AgentRuntime:
        if self.store is None:
            raise RuntimeError("AnalysisService requires a store for AgentRuntime.")
        if self.runtime is None:
            self.runtime = AgentRuntime(store=self.store, model_name=self.model_name, api_key=self.api_key)
        return self.runtime

    @staticmethod
    def default_roadmap(missing_skills: list[str]) -> list[RoadmapPhase]:
        top_skills = ", ".join(missing_skills[:3]) or "advanced role-specific capabilities"
        return [
            RoadmapPhase(
                phase="Phase 1 - Baseline Cleanup",
                timeline="Week 1",
                actions=[
                    "Rewrite CV bullets using measurable outcomes and concrete delivery impact.",
                    "Align headline and summary directly with the target role.",
                    "Create a weekly tracker for applications, referrals, and follow-ups.",
                ],
                expected_outcome="Stronger profile clarity and better first-screen relevance.",
            ),
            RoadmapPhase(
                phase="Phase 2 - Portfolio Proof",
                timeline="Week 2-3",
                actions=[
                    "Publish at least one role-relevant project case study with architecture notes.",
                    "Add README improvements with testing and deployment evidence.",
                    f"Address top missing skills: {top_skills}.",
                ],
                expected_outcome="Higher recruiter trust via public proof of execution quality.",
            ),
            RoadmapPhase(
                phase="Phase 3 - Interview Conversion",
                timeline="Week 4-6",
                actions=[
                    "Run role-specific mock interviews for system and behavioral rounds.",
                    "Prepare targeted outreach messaging for high-fit companies.",
                    "Review score trends weekly and revise strategy based on outcomes.",
                ],
                expected_outcome="Improved shortlist and interview conversion rates.",
            ),
        ]

    async def analyze(self, payload: AnalysisInput, analysis_id: int = 0) -> AnalysisResponse:
        runtime = self._get_runtime()
        run_result = await runtime.run(payload)
        heuristics = run_result.heuristics
        llm_data = run_result.llm_data

        strengths = llm_data.get("strengths") if isinstance(llm_data, dict) else None
        weaknesses = llm_data.get("weaknesses") if isinstance(llm_data, dict) else None
        missing = llm_data.get("missing_skills") if isinstance(llm_data, dict) else None
        roadmap_raw = llm_data.get("roadmap") if isinstance(llm_data, dict) else None
        dashboard_raw = llm_data.get("dashboard_signals") if isinstance(llm_data, dict) else None
        governance_raw = llm_data.get("governance") if isinstance(llm_data, dict) else None
        confidence_raw = llm_data.get("confidence") if isinstance(llm_data, dict) else None
        rationale_raw = llm_data.get("rationale") if isinstance(llm_data, dict) else None

        try:
            roadmap = [RoadmapPhase.model_validate(item) for item in (roadmap_raw or [])]
        except Exception:
            roadmap = []

        try:
            dashboard_signals = DashboardSignals.model_validate(dashboard_raw or {})
        except Exception:
            dashboard_signals = FALLBACK_DASHBOARD_SIGNALS

        try:
            governance = GovernanceSignals.model_validate(governance_raw or {})
        except Exception:
            governance = FALLBACK_GOVERNANCE

        confidence = "medium"
        if confidence_raw in {"low", "medium", "high"}:
            confidence = confidence_raw

        rationale = list(heuristics.rationale)
        rationale.append(f"Agent plan executed: {', '.join(run_result.plan_steps)}")
        rationale.append(f"Agent tools used: {', '.join(run_result.tool_results.keys())}")
        baseline = run_result.memory_context.get("tenant_baseline", {})
        rationale.append(
            f"Tenant memory baseline sample size: {baseline.get('sample_size', 0)}"
        )
        rationale.append(f"Agent iterations executed: {len(run_result.iterations_trace)}")
        if run_result.policy_notes:
            rationale.extend(run_result.policy_notes)
        if run_result.reflection_summary:
            rationale.append(f"Reflection summary: {' | '.join(run_result.reflection_summary[:3])}")
        if isinstance(rationale_raw, list):
            rationale.extend([str(item) for item in rationale_raw])

        model_used = run_result.model_used

        return AnalysisResponse(
            analysis_id=analysis_id,
            scores=heuristics.scores,
            strengths=strengths if isinstance(strengths, list) and strengths else heuristics.strengths,
            weaknesses=weaknesses if isinstance(weaknesses, list) and weaknesses else heuristics.weaknesses,
            missing_skills=missing if isinstance(missing, list) and missing else heuristics.missing_skills,
            roadmap=roadmap if roadmap else self.default_roadmap(heuristics.missing_skills),
            dashboard_signals=dashboard_signals,
            governance=governance,
            audit=AnalysisAudit(
                generated_at=datetime.utcnow(),
                model=model_used,
                confidence=confidence,
                rationale=rationale,
            ),
            agent_trace=AgentTrace(
                plan_steps=run_result.plan_steps,
                tools_used=list(run_result.tool_results.keys()),
                memory_summary={
                    "recent_candidate_runs": len(run_result.memory_context.get("recent_candidate_runs", [])),
                    "tenant_baseline_samples": int(
                        run_result.memory_context.get("tenant_baseline", {}).get("sample_size", 0)
                    ),
                },
                policy_notes=run_result.policy_notes,
                model_fallback=run_result.model_fallback,
                tool_confidence=run_result.tool_confidence,
                reflection_summary=run_result.reflection_summary,
                iterations=run_result.iterations_trace,
            ),
        )
