from __future__ import annotations

from dataclasses import dataclass

from .models import AnalysisInput, ScoreBreakdown


ROLE_SKILLS: dict[str, list[str]] = {
    "frontend engineer": ["react", "typescript", "ui", "css", "testing"],
    "backend engineer": ["python", "api", "database", "system design", "testing"],
    "full stack engineer": ["react", "python", "api", "database", "typescript"],
    "ai engineer": ["python", "machine learning", "llm", "prompt", "evaluation"],
    "data engineer": ["sql", "python", "etl", "warehouse", "pipeline"],
}


@dataclass
class HeuristicAssessment:
    scores: ScoreBreakdown
    strengths: list[str]
    weaknesses: list[str]
    missing_skills: list[str]
    rationale: list[str]


def _clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))


def _contains_any(text: str, terms: list[str]) -> int:
    text_lower = text.lower()
    return sum(1 for term in terms if term in text_lower)


def infer_role_skills(role: str) -> list[str]:
    role_lower = role.lower()
    for key, skills in ROLE_SKILLS.items():
        if key in role_lower:
            return skills
    return ["communication", "problem solving", "ownership", "execution", "teamwork"]


def _cv_score(payload: AnalysisInput) -> int:
    text = payload.cv_text.lower()
    length_score = min(len(payload.cv_text) / 40, 30)
    structure_score = _contains_any(text, ["experience", "projects", "skills", "education", "impact"]) * 6
    metric_score = _contains_any(text, ["%", "increased", "reduced", "improved", "launched", "delivered"]) * 4
    role_alignment = _contains_any(text, infer_role_skills(payload.target_role)) * 5
    return _clamp_score(length_score + structure_score + metric_score + role_alignment)


def _job_search_score(summary: str) -> int:
    lower = summary.lower()
    strategy_signals = _contains_any(
        lower,
        ["target companies", "network", "portfolio", "referral", "follow up", "weekly", "tracker"],
    )
    consistency_signals = _contains_any(lower, ["daily", "weekly", "schedule", "plan", "timeline"])
    score = 35 + strategy_signals * 8 + consistency_signals * 6 + min(len(summary) / 50, 15)
    return _clamp_score(score)


def _project_quality_score(payload: AnalysisInput) -> int:
    cv_text = payload.cv_text.lower()
    repo_signal = 20 if payload.github_url else 5
    quality_signals = _contains_any(
        cv_text,
        ["github", "open source", "ci/cd", "test", "documentation", "architecture", "scalable"],
    )
    return _clamp_score(25 + repo_signal + quality_signals * 7)


def _skill_gap(payload: AnalysisInput) -> tuple[int, list[str]]:
    required_skills = infer_role_skills(payload.target_role)
    profile_text = f"{payload.cv_text} {payload.declared_skills}".lower()
    missing = [skill for skill in required_skills if skill not in profile_text]
    covered_count = len(required_skills) - len(missing)
    score = _clamp_score((covered_count / len(required_skills)) * 100)
    return score, missing


def _overall(scores: ScoreBreakdown) -> int:
    weighted = (
        scores.cv_score * 0.30
        + scores.job_search_score * 0.20
        + scores.project_quality_score * 0.20
        + scores.skill_gap_score * 0.30
    )
    return _clamp_score(weighted)


def build_heuristic_assessment(payload: AnalysisInput) -> HeuristicAssessment:
    cv_score = _cv_score(payload)
    job_score = _job_search_score(payload.job_search_summary)
    project_score = _project_quality_score(payload)
    gap_score, missing_skills = _skill_gap(payload)

    base_scores = ScoreBreakdown(
        cv_score=cv_score,
        job_search_score=job_score,
        project_quality_score=project_score,
        skill_gap_score=gap_score,
        overall_score=0,
    )
    base_scores.overall_score = _overall(base_scores)

    strengths: list[str] = []
    weaknesses: list[str] = []

    if base_scores.cv_score >= 70:
        strengths.append("CV has measurable impact language and role alignment.")
    if base_scores.job_search_score >= 70:
        strengths.append("Job-search workflow includes repeatable planning and follow-up.")
    if base_scores.project_quality_score >= 70:
        strengths.append("Portfolio evidence is strong and technically credible.")
    if base_scores.skill_gap_score >= 70:
        strengths.append("Profile covers most target-role skills.")

    if base_scores.cv_score < 65:
        weaknesses.append("CV structure and measurable achievements need clearer evidence.")
    if base_scores.job_search_score < 65:
        weaknesses.append("Job-search process lacks consistency and measurable routine.")
    if base_scores.project_quality_score < 65:
        weaknesses.append("Project quality proof is weak or insufficiently visible.")
    if base_scores.skill_gap_score < 65:
        weaknesses.append("Critical role-specific skills are missing.")

    rationale = [
        f"Role inferred for analysis: {payload.target_role}.",
        f"Missing role-critical skills detected: {len(missing_skills)}.",
        "Scores are explainable and derived from deterministic evaluation rules.",
    ]

    return HeuristicAssessment(
        scores=base_scores,
        strengths=strengths,
        weaknesses=weaknesses,
        missing_skills=missing_skills,
        rationale=rationale,
    )
