from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path


class SQLiteStore:
    def __init__(self, db_path: str = "backend/data/cpia.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _ensure_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_id TEXT NOT NULL,
                    candidate_name TEXT NOT NULL,
                    target_role TEXT NOT NULL,
                    cv_score INTEGER NOT NULL,
                    job_search_score INTEGER NOT NULL,
                    project_quality_score INTEGER NOT NULL,
                    skill_gap_score INTEGER NOT NULL,
                    overall_score INTEGER NOT NULL,
                    confidence TEXT NOT NULL,
                    model TEXT NOT NULL,
                    generated_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    response_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    tenant_id TEXT NOT NULL,
                    candidate_name TEXT NOT NULL,
                    details TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def insert_analysis(
        self,
        *,
        tenant_id: str,
        candidate_name: str,
        target_role: str,
        cv_score: int,
        job_search_score: int,
        project_quality_score: int,
        skill_gap_score: int,
        overall_score: int,
        confidence: str,
        model: str,
        payload_json: dict,
        response_json: dict,
    ) -> int:
        generated_at = datetime.utcnow().isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO analyses (
                    tenant_id, candidate_name, target_role, cv_score, job_search_score,
                    project_quality_score, skill_gap_score, overall_score, confidence, model,
                    generated_at, payload_json, response_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tenant_id,
                    candidate_name,
                    target_role,
                    cv_score,
                    job_search_score,
                    project_quality_score,
                    skill_gap_score,
                    overall_score,
                    confidence,
                    model,
                    generated_at,
                    json.dumps(payload_json),
                    json.dumps(response_json),
                ),
            )
            analysis_id = int(cursor.lastrowid)
        return analysis_id

    def log_event(self, *, event_type: str, tenant_id: str, candidate_name: str, details: str) -> None:
        created_at = datetime.utcnow().isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO events (event_type, tenant_id, candidate_name, details, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (event_type, tenant_id, candidate_name, details, created_at),
            )

    def hr_queue(self, limit: int = 10) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, tenant_id, candidate_name, target_role, overall_score, generated_at
                FROM analyses
                ORDER BY generated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        def risk(score: int) -> str:
            if score < 55:
                return "high"
            if score < 75:
                return "medium"
            return "low"

        items: list[dict] = []
        for row in rows:
            current_risk = risk(row["overall_score"])
            action = {
                "high": "Schedule immediate 1:1 profile coaching and weekly follow-up.",
                "medium": "Assign targeted skill plan and monitor score delta next week.",
                "low": "Move candidate to fast-track interview preparation lane.",
            }[current_risk]
            items.append(
                {
                    "analysis_id": row["id"],
                    "tenant_id": row["tenant_id"],
                    "candidate_name": row["candidate_name"],
                    "target_role": row["target_role"],
                    "overall_score": row["overall_score"],
                    "risk_level": current_risk,
                    "consultant_action": action,
                    "generated_at": row["generated_at"],
                }
            )
        return items

    def admin_metrics(self) -> dict:
        with self._connect() as connection:
            totals = connection.execute(
                """
                SELECT
                  COUNT(*) AS total_analyses,
                  COUNT(DISTINCT candidate_name) AS unique_candidates,
                  AVG(overall_score) AS avg_overall_score,
                  AVG(cv_score) AS avg_cv_score,
                  AVG(job_search_score) AS avg_job_search_score,
                  AVG(project_quality_score) AS avg_project_quality_score,
                  AVG(skill_gap_score) AS avg_skill_gap_score
                FROM analyses
                """
            ).fetchone()
            risk_counts = connection.execute(
                """
                SELECT
                  SUM(CASE WHEN overall_score < 55 THEN 1 ELSE 0 END) AS high_risk_count,
                  SUM(CASE WHEN overall_score >= 55 AND overall_score < 75 THEN 1 ELSE 0 END) AS medium_risk_count,
                  SUM(CASE WHEN overall_score >= 75 THEN 1 ELSE 0 END) AS low_risk_count
                FROM analyses
                """
            ).fetchone()

        return {
            "total_analyses": totals["total_analyses"] or 0,
            "unique_candidates": totals["unique_candidates"] or 0,
            "avg_overall_score": round(float(totals["avg_overall_score"] or 0), 2),
            "avg_cv_score": round(float(totals["avg_cv_score"] or 0), 2),
            "avg_job_search_score": round(float(totals["avg_job_search_score"] or 0), 2),
            "avg_project_quality_score": round(float(totals["avg_project_quality_score"] or 0), 2),
            "avg_skill_gap_score": round(float(totals["avg_skill_gap_score"] or 0), 2),
            "high_risk_count": risk_counts["high_risk_count"] or 0,
            "medium_risk_count": risk_counts["medium_risk_count"] or 0,
            "low_risk_count": risk_counts["low_risk_count"] or 0,
        }

    def licensing_usage(self, tenant_id: str) -> dict:
        with self._connect() as connection:
            analysis_row = connection.execute(
                """
                SELECT COUNT(*) AS analysis_count, MAX(generated_at) AS last_activity_at
                FROM analyses
                WHERE tenant_id = ?
                """,
                (tenant_id,),
            ).fetchone()
            event_row = connection.execute(
                """
                SELECT COUNT(*) AS request_count
                FROM events
                WHERE tenant_id = ?
                """,
                (tenant_id,),
            ).fetchone()

        return {
            "tenant_id": tenant_id,
            "request_count": event_row["request_count"] or 0,
            "analysis_count": analysis_row["analysis_count"] or 0,
            "last_activity_at": analysis_row["last_activity_at"],
        }

    def list_events(self, limit: int = 50) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, event_type, tenant_id, candidate_name, details, created_at
                FROM events
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                "event_id": row["id"],
                "event_type": row["event_type"],
                "tenant_id": row["tenant_id"],
                "candidate_name": row["candidate_name"],
                "details": row["details"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def recent_candidate_memory(self, tenant_id: str, candidate_name: str, limit: int = 5) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, generated_at, overall_score, response_json
                FROM analyses
                WHERE tenant_id = ? AND candidate_name = ?
                ORDER BY generated_at DESC
                LIMIT ?
                """,
                (tenant_id, candidate_name, limit),
            ).fetchall()

        items: list[dict] = []
        for row in rows:
            summary: dict = {
                "analysis_id": row["id"],
                "generated_at": row["generated_at"],
                "overall_score": row["overall_score"],
                "strengths": [],
                "weaknesses": [],
                "missing_skills": [],
            }
            try:
                parsed = json.loads(row["response_json"])
                summary["strengths"] = parsed.get("strengths", [])[:3]
                summary["weaknesses"] = parsed.get("weaknesses", [])[:3]
                summary["missing_skills"] = parsed.get("missing_skills", [])[:5]
            except json.JSONDecodeError:
                pass
            items.append(summary)
        return items

    def tenant_score_baseline(self, tenant_id: str) -> dict:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                  COUNT(*) AS sample_size,
                  AVG(overall_score) AS avg_overall_score,
                  AVG(cv_score) AS avg_cv_score,
                  AVG(job_search_score) AS avg_job_search_score,
                  AVG(project_quality_score) AS avg_project_quality_score,
                  AVG(skill_gap_score) AS avg_skill_gap_score
                FROM analyses
                WHERE tenant_id = ?
                """,
                (tenant_id,),
            ).fetchone()

        return {
            "sample_size": row["sample_size"] or 0,
            "avg_overall_score": round(float(row["avg_overall_score"] or 0), 2),
            "avg_cv_score": round(float(row["avg_cv_score"] or 0), 2),
            "avg_job_search_score": round(float(row["avg_job_search_score"] or 0), 2),
            "avg_project_quality_score": round(float(row["avg_project_quality_score"] or 0), 2),
            "avg_skill_gap_score": round(float(row["avg_skill_gap_score"] or 0), 2),
        }
