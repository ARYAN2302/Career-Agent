from __future__ import annotations

import json

from .models import AnalysisInput
from .scoring import HeuristicAssessment


def build_gemini_prompt(payload: AnalysisInput, heuristics: HeuristicAssessment) -> str:
    payload_json = payload.model_dump(mode="json")
    heuristics_json = {
        "scores": heuristics.scores.model_dump(),
        "strengths": heuristics.strengths,
        "weaknesses": heuristics.weaknesses,
        "missing_skills": heuristics.missing_skills,
        "rationale": heuristics.rationale,
    }

    return f"""
You are Career Portfolio Intelligence Agent (CPIA) for JSO Phase-2.
Return strict JSON only. Do not return markdown.

Input:
{json.dumps(payload_json, indent=2)}

Heuristic baseline:
{json.dumps(heuristics_json, indent=2)}

Return JSON with exact schema:
{{
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_skills": ["..."],
  "roadmap": [
    {{
      "phase": "...",
      "timeline": "...",
      "actions": ["..."],
      "expected_outcome": "..."
    }}
  ],
  "dashboard_signals": {{
    "user_dashboard": "...",
    "hr_consultant_dashboard": "...",
    "super_admin_dashboard": "...",
    "licensing_dashboard": "..."
  }},
  "governance": {{
    "transparency": "...",
    "workers": "...",
    "community": "...",
    "environment": "...",
    "customers": "...",
    "sustainability": "..."
  }},
  "confidence": "low|medium|high",
  "rationale": ["..."]
}}

Rules:
1) Roadmap must have exactly 3 phases.
2) Every phase must contain 3 to 5 concrete actions.
3) Include all Part C pillars in governance fields.
4) Recommendations must be practical within 4 to 6 weeks.
""".strip()


def build_agent_prompt(
    *,
    payload: AnalysisInput,
    heuristics: HeuristicAssessment,
    memory_context: dict,
    tool_results: dict,
    plan_steps: list[str],
  reflection_context: dict,
) -> str:
    payload_json = payload.model_dump(mode="json")
    heuristics_json = {
        "scores": heuristics.scores.model_dump(),
        "strengths": heuristics.strengths,
        "weaknesses": heuristics.weaknesses,
        "missing_skills": heuristics.missing_skills,
        "rationale": heuristics.rationale,
    }

    return f"""
You are CPIA AgentRuntime for JSO Phase-2.
You must reason over: deterministic heuristics + memory context + tool results.
Return strict JSON only. Do not return markdown.

Execution Plan:
{json.dumps(plan_steps, indent=2)}

Input:
{json.dumps(payload_json, indent=2)}

Heuristic Baseline:
{json.dumps(heuristics_json, indent=2)}

Memory Context:
{json.dumps(memory_context, indent=2)}

Tool Results:
{json.dumps(tool_results, indent=2)}

Reflection Context:
{json.dumps(reflection_context, indent=2)}

Return JSON with exact schema:
{{
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_skills": ["..."],
  "roadmap": [
    {{
      "phase": "...",
      "timeline": "...",
      "actions": ["..."],
      "expected_outcome": "..."
    }}
  ],
  "dashboard_signals": {{
    "user_dashboard": "...",
    "hr_consultant_dashboard": "...",
    "super_admin_dashboard": "...",
    "licensing_dashboard": "..."
  }},
  "governance": {{
    "transparency": "...",
    "workers": "...",
    "community": "...",
    "environment": "...",
    "customers": "...",
    "sustainability": "..."
  }},
  "confidence": "low|medium|high",
  "rationale": ["..."]
}}

Policy Rules:
1) Recommendations must stay job-related and skill-focused.
2) Do not include protected-attribute based advice.
3) Roadmap must have exactly 3 phases with 3 to 5 concrete actions each.
4) Keep output practical for 4 to 6 weeks execution.
""".strip()


def extract_json(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("{"):
        return json.loads(text)

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start : end + 1])

    raise ValueError("No JSON object found in model response")
