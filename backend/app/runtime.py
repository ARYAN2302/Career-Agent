from __future__ import annotations

import json
import os
from dataclasses import dataclass
from statistics import mean
from typing import Any, Callable

import httpx

from .models import AnalysisInput
from .prompting import build_agent_prompt, extract_json
from .scoring import HeuristicAssessment, build_heuristic_assessment, infer_role_skills
from .store import SQLiteStore

ToolCallable = Callable[[AnalysisInput, HeuristicAssessment, dict[str, Any]], dict[str, Any]]


@dataclass
class AgentRunResult:
    heuristics: HeuristicAssessment
    llm_data: dict[str, Any] | None
    memory_context: dict[str, Any]
    tool_results: dict[str, Any]
    tool_confidence: dict[str, float]
    plan_steps: list[str]
    iterations_trace: list[dict[str, Any]]
    reflection_summary: list[str]
    model_used: str
    policy_notes: list[str]
    model_fallback: bool


class AgentRuntime:
    def __init__(self, *, store: SQLiteStore, model_name: str, api_key: str) -> None:
        self.store = store
        self.model_name = model_name
        self.api_key = api_key
        self.max_iterations = 2
        configured_fallbacks = os.getenv("GEMINI_FALLBACK_MODELS", "").strip()
        parsed_fallbacks = [item.strip() for item in configured_fallbacks.split(",") if item.strip()]
        self.fallback_models = parsed_fallbacks or ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-2.5-flash"]
        self.tools: dict[str, ToolCallable] = {
            "skill_gap_inspector": self._skill_gap_inspector,
            "cv_signal_scanner": self._cv_signal_scanner,
            "tenant_benchmark": self._tenant_benchmark,
            "risk_flagger": self._risk_flagger,
            "intervention_priority_ranker": self._intervention_priority_ranker,
            "roadmap_feasibility_checker": self._roadmap_feasibility_checker,
        }

    def _build_plan(
        self,
        memory_context: dict[str, Any],
        iteration_index: int,
        reflection_notes: list[str],
    ) -> list[str]:
        plan = ["skill_gap_inspector", "cv_signal_scanner", "tenant_benchmark", "risk_flagger"]
        if iteration_index > 0:
            plan.extend(["intervention_priority_ranker", "roadmap_feasibility_checker"])

        if memory_context.get("recent_candidate_runs"):
            plan.append("historical_pattern_check")

        if any("insufficient" in note.lower() for note in reflection_notes):
            plan.append("roadmap_feasibility_checker")

        deduped: list[str] = []
        for step in plan:
            if step not in deduped:
                deduped.append(step)
        return deduped

    def _load_memory(self, payload: AnalysisInput) -> dict[str, Any]:
        recent_runs = self.store.recent_candidate_memory(payload.tenant_id, payload.candidate_name, limit=5)
        tenant_baseline = self.store.tenant_score_baseline(payload.tenant_id)
        return {
            "recent_candidate_runs": recent_runs,
            "tenant_baseline": tenant_baseline,
        }

    def _run_tools(
        self,
        payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        memory_context: dict[str, Any],
        plan_steps: list[str],
    ) -> tuple[dict[str, Any], dict[str, float]]:
        results: dict[str, Any] = {}
        confidences: dict[str, float] = {}
        for step in plan_steps:
            if step == "historical_pattern_check":
                output = self._historical_pattern_check(memory_context)
                results[step] = output
                confidences[step] = self._estimate_tool_confidence(step, output, heuristics)
                continue

            tool = self.tools.get(step)
            if not tool:
                continue
            output = tool(payload, heuristics, memory_context)
            results[step] = output
            confidences[step] = self._estimate_tool_confidence(step, output, heuristics)
        return results, confidences

    def _skill_gap_inspector(
        self,
        payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        _memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        required_skills = infer_role_skills(payload.target_role)
        return {
            "required_skills": required_skills,
            "missing_skills": heuristics.missing_skills,
            "coverage_percent": heuristics.scores.skill_gap_score,
        }

    def _cv_signal_scanner(
        self,
        payload: AnalysisInput,
        _heuristics: HeuristicAssessment,
        _memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        text = payload.cv_text.lower()
        quantified_terms = ["%", "increased", "reduced", "improved", "saved", "launched", "delivered"]
        structure_terms = ["experience", "projects", "skills", "education", "impact"]
        quantified_hits = [term for term in quantified_terms if term in text]
        structure_hits = [term for term in structure_terms if term in text]
        return {
            "quantified_signal_count": len(quantified_hits),
            "structure_signal_count": len(structure_hits),
            "signals_found": sorted(set(quantified_hits + structure_hits)),
        }

    def _tenant_benchmark(
        self,
        _payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        baseline = memory_context.get("tenant_baseline", {})
        avg_overall = float(baseline.get("avg_overall_score", 0))
        delta = round(heuristics.scores.overall_score - avg_overall, 2)
        return {
            "tenant_avg_overall": avg_overall,
            "current_overall": heuristics.scores.overall_score,
            "delta_vs_tenant_avg": delta,
            "sample_size": baseline.get("sample_size", 0),
        }

    def _risk_flagger(
        self,
        _payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        _memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        flags: list[str] = []
        if heuristics.scores.cv_score < 55:
            flags.append("cv_quality_risk")
        if heuristics.scores.job_search_score < 55:
            flags.append("job_strategy_risk")
        if heuristics.scores.project_quality_score < 55:
            flags.append("project_evidence_risk")
        if heuristics.scores.skill_gap_score < 55:
            flags.append("skill_gap_risk")
        return {
            "risk_flags": flags,
            "risk_level": "high" if len(flags) >= 3 else "medium" if len(flags) == 2 else "low",
        }

    def _intervention_priority_ranker(
        self,
        _payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        _memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        priorities: list[dict[str, Any]] = []
        score_map = {
            "cv": heuristics.scores.cv_score,
            "job_search": heuristics.scores.job_search_score,
            "project_quality": heuristics.scores.project_quality_score,
            "skill_gap": heuristics.scores.skill_gap_score,
        }
        ranked = sorted(score_map.items(), key=lambda item: item[1])
        for area, score in ranked:
            priorities.append(
                {
                    "area": area,
                    "score": score,
                    "priority": "high" if score < 55 else "medium" if score < 75 else "low",
                }
            )
        return {"priorities": priorities}

    def _roadmap_feasibility_checker(
        self,
        _payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        memory_context: dict[str, Any],
    ) -> dict[str, Any]:
        baseline = memory_context.get("tenant_baseline", {})
        sample_size = int(baseline.get("sample_size", 0))
        target_gain = 15 if heuristics.scores.overall_score < 55 else 8
        confidence = "high" if sample_size >= 10 else "medium" if sample_size >= 3 else "low"
        return {
            "target_overall_gain": target_gain,
            "feasibility_confidence": confidence,
            "needs_additional_human_review": heuristics.scores.overall_score < 45,
        }

    def _historical_pattern_check(self, memory_context: dict[str, Any]) -> dict[str, Any]:
        previous_runs = memory_context.get("recent_candidate_runs", [])
        if not previous_runs:
            return {"trend": "new_candidate", "summary": "No prior analyses found."}

        scores = [int(run.get("overall_score", 0)) for run in previous_runs]
        if len(scores) == 1:
            return {"trend": "single_run", "summary": "Only one prior analysis available."}

        trend = "improving" if scores[0] >= scores[-1] else "declining"
        return {
            "trend": trend,
            "latest_score": scores[0],
            "oldest_score": scores[-1],
            "delta": scores[0] - scores[-1],
        }

    def _estimate_tool_confidence(
        self,
        tool_name: str,
        output: dict[str, Any],
        heuristics: HeuristicAssessment,
    ) -> float:
        if tool_name == "risk_flagger":
            level = output.get("risk_level", "medium")
            return {"high": 0.9, "medium": 0.8, "low": 0.7}.get(level, 0.75)

        if tool_name == "skill_gap_inspector":
            missing = len(output.get("missing_skills", []))
            return max(0.6, min(0.95, 0.9 - missing * 0.05))

        if tool_name == "cv_signal_scanner":
            signals = int(output.get("quantified_signal_count", 0)) + int(output.get("structure_signal_count", 0))
            return max(0.55, min(0.9, 0.55 + signals * 0.03))

        if tool_name == "tenant_benchmark":
            sample = int(output.get("sample_size", 0))
            return 0.85 if sample >= 10 else 0.75 if sample >= 3 else 0.6

        if tool_name == "historical_pattern_check":
            trend = output.get("trend", "new_candidate")
            return 0.8 if trend in {"improving", "declining"} else 0.65

        if tool_name == "intervention_priority_ranker":
            return 0.78

        if tool_name == "roadmap_feasibility_checker":
            feas = output.get("feasibility_confidence", "low")
            return {"high": 0.88, "medium": 0.76, "low": 0.62}.get(feas, 0.7)

        score_floor = heuristics.scores.overall_score / 100
        return max(0.5, min(0.85, score_floor))

    def _reflect_iteration(
        self,
        heuristics: HeuristicAssessment,
        tool_results: dict[str, Any],
        tool_confidence: dict[str, float],
        iteration_index: int,
    ) -> dict[str, Any]:
        notes: list[str] = []

        risk_result = tool_results.get("risk_flagger", {})
        if risk_result.get("risk_level") == "high":
            notes.append("High risk profile detected; prioritize intervention planning.")

        cv_result = tool_results.get("cv_signal_scanner", {})
        if int(cv_result.get("quantified_signal_count", 0)) < 2:
            notes.append("Insufficient quantified CV signals; require measurable impact recommendations.")

        if len(heuristics.missing_skills) >= 3:
            notes.append("Skill gap is material; roadmap should include fast-track upskilling.")

        low_conf_tools = [name for name, value in tool_confidence.items() if value < 0.65]
        if low_conf_tools:
            notes.append(f"Low-confidence tools detected: {', '.join(low_conf_tools)}.")

        ready_for_synthesis = iteration_index > 0 or (not low_conf_tools and len(notes) <= 1)

        return {
            "notes": notes if notes else ["Iteration outputs are sufficient for synthesis."],
            "ready_for_synthesis": ready_for_synthesis,
        }

    async def _call_model(
        self,
        payload: AnalysisInput,
        heuristics: HeuristicAssessment,
        memory_context: dict[str, Any],
        tool_results: dict[str, Any],
        plan_steps: list[str],
        reflection_context: dict[str, Any],
    ) -> tuple[dict[str, Any] | None, str | None, list[str]]:
        model_notes: list[str] = []
        if not self.api_key:
            model_notes.append("Model API key missing; deterministic fallback used.")
            return None, None, model_notes

        prompt = build_agent_prompt(
            payload=payload,
            heuristics=heuristics,
            memory_context=memory_context,
            tool_results=tool_results,
            plan_steps=plan_steps,
            reflection_context=reflection_context,
        )
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }

        candidate_models: list[str] = []
        for model in [self.model_name, *self.fallback_models]:
            if model not in candidate_models:
                candidate_models.append(model)

        async with httpx.AsyncClient(timeout=25.0) as client:
            for model in candidate_models:
                endpoint = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{model}:generateContent?key={self.api_key}"
                )
                response = await client.post(endpoint, json=body)
                if response.status_code >= 400:
                    model_notes.append(f"Model {model} failed with status {response.status_code}.")
                    continue

                response_payload = response.json()
                candidates = response_payload.get("candidates", [])
                if not candidates:
                    model_notes.append(f"Model {model} returned no candidates.")
                    continue

                parts = candidates[0].get("content", {}).get("parts", [])
                raw_text = "\n".join(part.get("text", "") for part in parts)
                if not raw_text.strip():
                    model_notes.append(f"Model {model} returned empty content.")
                    continue

                try:
                    return extract_json(raw_text), model, model_notes
                except (json.JSONDecodeError, ValueError):
                    model_notes.append(f"Model {model} returned non-JSON output.")
                    continue

        model_notes.append("All configured models failed; deterministic fallback used.")
        return None, None, model_notes

    @staticmethod
    def _enforce_policy(llm_data: dict[str, Any] | None) -> tuple[dict[str, Any] | None, list[str]]:
        notes: list[str] = []
        if not llm_data:
            notes.append("No model output to sanitize; deterministic fallback path active.")
            return None, notes

        blocked_terms = {"gender", "religion", "caste", "race", "ethnicity"}

        def sanitize_text(value: str) -> str:
            lowered = value.lower()
            if any(term in lowered for term in blocked_terms):
                notes.append("Sensitive non-job-related text removed by policy filter.")
                return "Removed potentially sensitive or non-job-related recommendation."
            return value

        for key in ("strengths", "weaknesses", "missing_skills", "rationale"):
            if isinstance(llm_data.get(key), list):
                llm_data[key] = [sanitize_text(str(item)) for item in llm_data[key]]

        if isinstance(llm_data.get("roadmap"), list):
            sanitized_roadmap = []
            for phase in llm_data["roadmap"]:
                if not isinstance(phase, dict):
                    continue
                actions = phase.get("actions", [])
                if isinstance(actions, list):
                    phase["actions"] = [sanitize_text(str(action)) for action in actions][:5]
                sanitized_roadmap.append(phase)
            llm_data["roadmap"] = sanitized_roadmap[:3]

        return llm_data, notes

    async def run(self, payload: AnalysisInput) -> AgentRunResult:
        heuristics = build_heuristic_assessment(payload)
        memory_context = self._load_memory(payload)
        all_tool_results: dict[str, Any] = {}
        all_tool_confidence: dict[str, float] = {}
        reflection_summary: list[str] = []
        iterations_trace: list[dict[str, Any]] = []
        final_plan_steps: list[str] = []

        for iteration_index in range(self.max_iterations):
            plan_steps = self._build_plan(memory_context, iteration_index, reflection_summary)
            final_plan_steps = plan_steps

            tool_results, tool_confidence = self._run_tools(payload, heuristics, memory_context, plan_steps)
            all_tool_results.update(tool_results)
            all_tool_confidence.update(tool_confidence)

            reflection = self._reflect_iteration(heuristics, tool_results, tool_confidence, iteration_index)
            notes = [str(item) for item in reflection.get("notes", [])]
            reflection_summary.extend(notes)

            avg_confidence = mean(tool_confidence.values()) if tool_confidence else 0.0
            iterations_trace.append(
                {
                    "iteration_index": iteration_index + 1,
                    "plan_steps": plan_steps,
                    "reflection_notes": notes,
                    "avg_confidence": round(float(avg_confidence), 2),
                }
            )

            if reflection.get("ready_for_synthesis"):
                break

        llm_data, resolved_model, model_notes = await self._call_model(
            payload,
            heuristics,
            memory_context,
            all_tool_results,
            final_plan_steps,
            {
                "iterations": iterations_trace,
                "summary": reflection_summary,
                "avg_tool_confidence": round(float(mean(all_tool_confidence.values())), 2)
                if all_tool_confidence
                else 0.0,
            },
        )
        llm_data, policy_notes = self._enforce_policy(llm_data)
        policy_notes.extend(model_notes)

        return AgentRunResult(
            heuristics=heuristics,
            llm_data=llm_data,
            memory_context=memory_context,
            tool_results=all_tool_results,
            tool_confidence={k: round(float(v), 2) for k, v in all_tool_confidence.items()},
            plan_steps=final_plan_steps,
            iterations_trace=iterations_trace,
            reflection_summary=reflection_summary,
            model_used=resolved_model if resolved_model else "heuristic-only",
            policy_notes=policy_notes,
            model_fallback=llm_data is None,
        )
