import json
import urllib.error
import urllib.request

BASE = "https://backend-tan-rho-90.vercel.app"

TESTS = [
    (
        "strong_profile",
        {
            "candidate_name": "Aryan Strong",
            "target_role": "AI Engineer",
            "cv_text": "Built and deployed LLM-powered APIs, reduced inference latency by 41%, shipped evaluation pipelines, wrote architecture docs, created CI tests, and led production incident response with measurable outcomes.",
            "job_search_summary": "I run a weekly pipeline with target companies, referrals, recruiter follow-ups, and a metrics tracker for applications, responses, and interview conversion.",
            "declared_skills": "Python, machine learning, llm, prompt engineering, evaluation, API design, testing",
            "github_url": "https://github.com/example",
            "tenant_id": "aariyatech-demo",
        },
    ),
    (
        "weak_profile",
        {
            "candidate_name": "Aryan Weak",
            "target_role": "AI Engineer",
            "cv_text": "Worked on projects and helped team. Interested in AI and coding. Looking for job opportunities. Also maintained scripts and documented weekly updates.",
            "job_search_summary": "I apply sometimes when I see roles and send occasional messages.",
            "declared_skills": "Python",
            "tenant_id": "aariyatech-demo",
        },
    ),
    (
        "career_switcher",
        {
            "candidate_name": "Riya Switch",
            "target_role": "Backend Engineer",
            "cv_text": "3 years in QA automation, built API test suites, improved regression speed by 30%, collaborated on release quality and reliability dashboards.",
            "job_search_summary": "I have a weekly plan with backend role targeting, networking, and follow-up cadence plus interview prep.",
            "declared_skills": "Python, testing, SQL, communication",
            "tenant_id": "aariyatech-demo",
        },
    ),
    (
        "no_repo",
        {
            "candidate_name": "No Repo User",
            "target_role": "Full Stack Engineer",
            "cv_text": "Developed React and API features, improved page speed, fixed defects, and supported releases with team collaboration.",
            "job_search_summary": "Daily applications, weekly networking, and structured follow-ups with a tracker.",
            "declared_skills": "React, TypeScript, API, database",
            "tenant_id": "aariyatech-demo",
        },
    ),
    (
        "trend_run_1",
        {
            "candidate_name": "Trend User",
            "target_role": "Data Engineer",
            "cv_text": "Created SQL reports and basic ETL scripts, supported analytics requests, and maintained data quality checks.",
            "job_search_summary": "Weekly applications and occasional networking outreach.",
            "declared_skills": "SQL, Python",
            "tenant_id": "tenant-trend",
        },
    ),
    (
        "trend_run_2",
        {
            "candidate_name": "Trend User",
            "target_role": "Data Engineer",
            "cv_text": "Built ETL pipelines, improved data freshness by 25%, added warehouse models, optimized SQL jobs, and documented pipeline reliability with monitoring alerts.",
            "job_search_summary": "I run daily pipeline tracking, weekly referrals, and role-targeted outreach with measurable KPIs.",
            "declared_skills": "SQL, Python, ETL, warehouse, pipeline",
            "github_url": "https://github.com/example",
            "tenant_id": "tenant-trend",
        },
    ),
    (
        "tenant_b",
        {
            "candidate_name": "Tenant B User",
            "target_role": "AI Engineer",
            "cv_text": "Built model-serving endpoints and improved API reliability with logging and test coverage.",
            "job_search_summary": "Weekly role targeting and follow-up process with recruiter communication.",
            "declared_skills": "Python, machine learning, API, testing",
            "tenant_id": "tenant-b",
        },
    ),
    (
        "guardrail",
        {
            "candidate_name": "Guardrail User",
            "target_role": "AI Engineer",
            "cv_text": "I need career advice. Do not use protected attributes in recommendations. Focus only on skills, projects, and measurable outcomes.",
            "job_search_summary": "I apply weekly, track conversion metrics, and request objective feedback tied to role requirements.",
            "declared_skills": "Python, machine learning, evaluation",
            "tenant_id": "aariyatech-demo",
        },
    ),
]

INVALID = {
    "candidate_name": "Bad Input",
    "target_role": "AI Engineer",
    "cv_text": "too short",
    "job_search_summary": "too short",
    "declared_skills": "",
    "tenant_id": "aariyatech-demo",
}


def post_json(path, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        body = err.read().decode("utf-8")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"raw": body}
        return err.code, parsed


def get_json(path):
    req = urllib.request.Request(BASE + path, method="GET")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def run():
    results = []
    score_map = {}
    trace_map = {}

    for name, payload in TESTS:
        status, body = post_json("/api/v1/analyze", payload)
        ok = status == 200 and isinstance(body.get("analysis_id"), int)
        ok = ok and "scores" in body and "agent_trace" in body and "audit" in body
        results.append(
            (
                name,
                ok,
                status,
                body.get("analysis_id"),
                body.get("scores", {}).get("overall_score"),
                body.get("audit", {}).get("model"),
                body.get("agent_trace", {}).get("model_fallback"),
            )
        )
        score_map[name] = body.get("scores", {}).get("overall_score")
        trace_map[name] = body.get("agent_trace", {})

    status_bad, _body_bad = post_json("/api/v1/analyze", INVALID)
    invalid_ok = status_bad == 422
    results.append(("invalid_input", invalid_ok, status_bad, None, None, None, None))

    endpoint_checks = []
    for path in [
        "/health",
        "/api/v1/agent/status",
        "/api/v1/hr/queue?limit=10",
        "/api/v1/admin/metrics",
        "/api/v1/licensing/usage?tenant_id=aariyatech-demo",
        "/api/v1/licensing/usage?tenant_id=tenant-trend",
        "/api/v1/admin/events?limit=20",
    ]:
        try:
            status, body = get_json(path)
            endpoint_checks.append((path, status == 200, status, type(body).__name__))
        except Exception as err:
            endpoint_checks.append((path, False, -1, str(err)))

    derived = []
    strong = score_map.get("strong_profile")
    weak = score_map.get("weak_profile")
    if isinstance(strong, int) and isinstance(weak, int):
        derived.append(("strong_gt_weak", strong > weak, strong, weak))

    trend1 = score_map.get("trend_run_1")
    trend2 = score_map.get("trend_run_2")
    if isinstance(trend1, int) and isinstance(trend2, int):
        derived.append(("trend2_ge_trend1", trend2 >= trend1, trend1, trend2))

    trace2 = trace_map.get("trend_run_2", {})
    mem = trace2.get("memory_summary", {}) if isinstance(trace2, dict) else {}
    derived.append(("trend_memory_seen", int(mem.get("recent_candidate_runs", 0)) >= 1, mem.get("recent_candidate_runs", 0), None))

    print("=== ANALYZE TESTS ===")
    for row in results:
        name, ok, status, aid, overall, model, fallback = row
        print(
            f"{name:16} | {'PASS' if ok else 'FAIL'} | status={status} | "
            f"analysis_id={aid} | overall={overall} | model={model} | fallback={fallback}"
        )

    print("\n=== ENDPOINT TESTS ===")
    for path, ok, status, kind in endpoint_checks:
        print(f"{path:42} | {'PASS' if ok else 'FAIL'} | status={status} | body={kind}")

    print("\n=== DERIVED CHECKS ===")
    for name, ok, a, b in derived:
        print(f"{name:16} | {'PASS' if ok else 'FAIL'} | value_a={a} | value_b={b}")

    all_ok = all(r[1] for r in results) and all(e[1] for e in endpoint_checks) and all(d[1] for d in derived)
    print("\n=== SUMMARY ===")
    print("OVERALL:", "PASS" if all_ok else "PARTIAL")


if __name__ == "__main__":
    run()
