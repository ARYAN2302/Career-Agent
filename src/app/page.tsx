"use client";

import { FormEvent, useMemo, useState } from "react";

import AuditPanel from "@/components/AuditPanel";
import RecommendationTimeline from "@/components/RecommendationTimeline";
import ScoreCard from "@/components/ScoreCard";
import {
  AdminMetricsResponse,
  AnalysisInput,
  AnalysisResponse,
  EventLogResponse,
  HRQueueResponse,
  LicensingUsageResponse,
} from "@/lib/types";

const defaultInput: AnalysisInput = {
  candidate_name: "",
  target_role: "AI Engineer",
  cv_text: "",
  job_search_summary: "",
  github_url: "",
  declared_skills: "Python, API design, React, SQL",
  tenant_id: "aariyatech-demo",
};

export default function Home() {
  const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

  const [input, setInput] = useState<AnalysisInput>(defaultInput);
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [hrQueue, setHrQueue] = useState<HRQueueResponse | null>(null);
  const [metrics, setMetrics] = useState<AdminMetricsResponse | null>(null);
  const [licensing, setLicensing] = useState<LicensingUsageResponse | null>(null);
  const [events, setEvents] = useState<EventLogResponse | null>(null);
  const [activeView, setActiveView] = useState<"user" | "hr" | "admin" | "licensing">("user");
  const [error, setError] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingDashboards, setIsLoadingDashboards] = useState(false);

  const scoreHints = useMemo(
    () => ({
      cvScore: "CV clarity, quantified impact, and target-role alignment.",
      jobSearchScore: "Consistency and execution quality of search process.",
      projectQualityScore: "Evidence quality from portfolio and public projects.",
      skillGapScore: "Coverage of role-critical skills inferred from target role.",
      overallScore: "Weighted readiness score for near-term interview conversion.",
    }),
    [],
  );

  async function fetchDashboardData(currentTenantId: string) {
    setIsLoadingDashboards(true);
    try {
      const [hrRes, adminRes, licensingRes, eventsRes] = await Promise.all([
        fetch(`${apiBaseUrl}/api/v1/hr/queue?limit=12`),
        fetch(`${apiBaseUrl}/api/v1/admin/metrics`),
        fetch(`${apiBaseUrl}/api/v1/licensing/usage?tenant_id=${encodeURIComponent(currentTenantId)}`),
        fetch(`${apiBaseUrl}/api/v1/admin/events?limit=25`),
      ]);

      const [hrPayload, adminPayload, licensingPayload, eventsPayload] = await Promise.all([
        hrRes.json(),
        adminRes.json(),
        licensingRes.json(),
        eventsRes.json(),
      ]);

      if (!hrRes.ok || !adminRes.ok || !licensingRes.ok || !eventsRes.ok) {
        throw new Error("Failed to load one or more dashboard datasets");
      }

      setHrQueue(hrPayload as HRQueueResponse);
      setMetrics(adminPayload as AdminMetricsResponse);
      setLicensing(licensingPayload as LicensingUsageResponse);
      setEvents(eventsPayload as EventLogResponse);
    } finally {
      setIsLoadingDashboards(false);
    }
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      const response = await fetch(`${apiBaseUrl}/api/v1/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(input),
      });

      const payload = (await response.json()) as AnalysisResponse | { error: string };
      if (!response.ok || "error" in payload) {
        throw new Error("error" in payload ? payload.error : "Failed to analyze profile");
      }

      setResult(payload);
      await fetchDashboardData(input.tenant_id);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Unexpected error");
      setResult(null);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-slate-100 text-slate-900">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_12%_15%,rgba(255,186,102,0.35),transparent_30%),radial-gradient(circle_at_82%_8%,rgba(45,212,191,0.28),transparent_28%),radial-gradient(circle_at_50%_90%,rgba(56,189,248,0.2),transparent_30%)]" />

      <main className="relative mx-auto max-w-6xl px-4 py-10 sm:px-8">
        <header className="rounded-3xl border border-white/70 bg-white/90 p-8 shadow-[0_20px_70px_-35px_rgba(15,23,42,0.45)] backdrop-blur">
          <p className="inline-flex rounded-full border border-cyan-200 bg-cyan-50 px-3 py-1 text-xs font-semibold uppercase tracking-[0.15em] text-cyan-800">
            Python Backend + Multi Dashboard System
          </p>
          <h1 className="mt-4 max-w-3xl text-3xl font-bold leading-tight sm:text-5xl">
            Career Portfolio Intelligence Agent
          </h1>
          <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-700 sm:text-base">
            Full system with Python FastAPI backend, SQLite persistence, event logs, and role-based dashboard views:
            User, HR Consultant, Super Admin, and Licensing.
          </p>
        </header>

        <section className="mt-8 grid gap-6 lg:grid-cols-[1fr,1.1fr]">
          <form onSubmit={onSubmit} className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold">Candidate Input</h2>
            <p className="mt-2 text-sm text-slate-600">Provide profile context. The agent returns transparent scoring and a 90-day roadmap.</p>

            <div className="mt-5 space-y-4">
              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">Candidate Name</span>
                <input
                  className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.candidate_name}
                  onChange={(event) => setInput((prev) => ({ ...prev, candidate_name: event.target.value }))}
                  placeholder="Aryan"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">Tenant ID</span>
                <input
                  className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.tenant_id}
                  onChange={(event) => setInput((prev) => ({ ...prev, tenant_id: event.target.value }))}
                  placeholder="aariyatech-demo"
                  required
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">Target Role</span>
                <input
                  className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.target_role}
                  onChange={(event) => setInput((prev) => ({ ...prev, target_role: event.target.value }))}
                  placeholder="AI Engineer"
                  required
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">Declared Skills</span>
                <input
                  className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.declared_skills}
                  onChange={(event) => setInput((prev) => ({ ...prev, declared_skills: event.target.value }))}
                  placeholder="Python, LLM evaluation, React, APIs"
                  required
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">GitHub/Bitbucket URL (optional)</span>
                <input
                  className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.github_url}
                  onChange={(event) => setInput((prev) => ({ ...prev, github_url: event.target.value }))}
                  placeholder="https://github.com/username"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">CV Excerpt</span>
                <textarea
                  className="min-h-36 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.cv_text}
                  onChange={(event) => setInput((prev) => ({ ...prev, cv_text: event.target.value }))}
                  placeholder="Paste your CV summary, projects, outcomes, and experience highlights..."
                  required
                />
              </label>

              <label className="block space-y-1">
                <span className="text-sm font-medium text-slate-700">Current Job Search Strategy</span>
                <textarea
                  className="min-h-28 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none ring-cyan-300 transition focus:ring"
                  value={input.job_search_summary}
                  onChange={(event) => setInput((prev) => ({ ...prev, job_search_summary: event.target.value }))}
                  placeholder="Describe your weekly application, referral, networking, and follow-up strategy..."
                  required
                />
              </label>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="mt-5 w-full rounded-xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-500"
            >
              {isLoading ? "Analyzing Profile..." : "Generate System Intelligence Report"}
            </button>

            <button
              type="button"
              onClick={() => fetchDashboardData(input.tenant_id).catch(() => setError("Failed to refresh dashboard data"))}
              disabled={isLoadingDashboards}
              className="mt-3 w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm font-semibold text-slate-800 transition hover:bg-slate-50 disabled:cursor-not-allowed"
            >
              {isLoadingDashboards ? "Refreshing Dashboard Data..." : "Refresh HR/Admin/Licensing Views"}
            </button>

            {error ? <p className="mt-3 text-sm font-medium text-rose-700">{error}</p> : null}
          </form>

          <div className="space-y-6">
            <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-semibold">How this Prototype Maps to Assignment</h2>
              <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-700">
                <li>Python FastAPI backend is now the core analysis and orchestration layer.</li>
                <li>Part B focus: CV score, job-search score, project quality, and skill gaps are generated by backend.</li>
                <li>Part A integration: distinct data views for all four dashboards are loaded via dedicated endpoints.</li>
                <li>Part C pillars remain explicit in governance output and audit trace.</li>
              </ul>
            </section>

            <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-semibold">Expected Demo Flow</h2>
              <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-700">
                <li>Paste profile context and target role.</li>
                <li>Run analysis to generate explainable scorecards.</li>
                <li>Review 90-day improvement roadmap and governance signals.</li>
                <li>Use rationale trace as an auditable explanation artifact.</li>
              </ol>
            </section>
          </div>
        </section>

        {result ? (
          <section className="mt-8 space-y-6">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <ScoreCard label="CV Score" score={result.scores.cv_score} hint={scoreHints.cvScore} />
              <ScoreCard label="Job Search Score" score={result.scores.job_search_score} hint={scoreHints.jobSearchScore} />
              <ScoreCard label="Project Quality" score={result.scores.project_quality_score} hint={scoreHints.projectQualityScore} />
              <ScoreCard label="Skill Gap Score" score={result.scores.skill_gap_score} hint={scoreHints.skillGapScore} />
              <ScoreCard label="Overall" score={result.scores.overall_score} hint={scoreHints.overallScore} />
            </div>

            <section className="rounded-3xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => setActiveView("user")}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${
                    activeView === "user" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  User Dashboard
                </button>
                <button
                  type="button"
                  onClick={() => setActiveView("hr")}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${
                    activeView === "hr" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  HR Consultant
                </button>
                <button
                  type="button"
                  onClick={() => setActiveView("admin")}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${
                    activeView === "admin" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  Super Admin
                </button>
                <button
                  type="button"
                  onClick={() => setActiveView("licensing")}
                  className={`rounded-full px-4 py-2 text-sm font-semibold ${
                    activeView === "licensing" ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  Licensing
                </button>
              </div>
            </section>

            {activeView === "user" ? <div className="grid gap-6 lg:grid-cols-2">
              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-semibold text-slate-900">Strengths</h2>
                <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-700">
                  {result.strengths.map((strength) => (
                    <li key={strength}>{strength}</li>
                  ))}
                </ul>
              </section>

              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-semibold text-slate-900">Gaps and Risks</h2>
                <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-700">
                  {result.weaknesses.map((weakness) => (
                    <li key={weakness}>{weakness}</li>
                  ))}
                </ul>

                <h3 className="mt-5 text-sm font-semibold uppercase tracking-wider text-slate-600">Missing skills</h3>
                <div className="mt-2 flex flex-wrap gap-2">
                  {result.missing_skills.length ? (
                    result.missing_skills.map((skill) => (
                      <span key={skill} className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-900">
                        {skill}
                      </span>
                    ))
                  ) : (
                    <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-900">
                      No critical gaps detected
                    </span>
                  )}
                </div>
              </section>
            </div> : null}

            {activeView === "hr" ? (
              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-semibold text-slate-900">HR Consultant Queue</h2>
                <p className="mt-2 text-sm text-slate-600">Candidates prioritized by readiness risk and recommended action.</p>
                <div className="mt-4 overflow-x-auto">
                  <table className="min-w-full text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-600">
                        <th className="py-2 pr-4">Candidate</th>
                        <th className="py-2 pr-4">Role</th>
                        <th className="py-2 pr-4">Score</th>
                        <th className="py-2 pr-4">Risk</th>
                        <th className="py-2">Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(hrQueue?.items ?? []).map((item) => (
                        <tr key={item.analysis_id} className="border-b border-slate-100 align-top text-slate-700">
                          <td className="py-2 pr-4 font-medium">{item.candidate_name}</td>
                          <td className="py-2 pr-4">{item.target_role}</td>
                          <td className="py-2 pr-4">{item.overall_score}</td>
                          <td className="py-2 pr-4 uppercase">{item.risk_level}</td>
                          <td className="py-2">{item.consultant_action}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            ) : null}

            {activeView === "admin" ? (
              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-semibold text-slate-900">Super Admin Metrics</h2>
                <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  <ScoreCard label="Total Analyses" score={metrics?.total_analyses ?? 0} hint="Total analysis runs across tenants." />
                  <ScoreCard label="Unique Candidates" score={metrics?.unique_candidates ?? 0} hint="Distinct candidates evaluated." />
                  <ScoreCard label="Avg Overall" score={Math.round(metrics?.avg_overall_score ?? 0)} hint="Average readiness score." />
                </div>
                <div className="mt-4 rounded-2xl bg-slate-50 p-4 text-sm text-slate-700">
                  <p>Risk distribution: High {metrics?.high_risk_count ?? 0}, Medium {metrics?.medium_risk_count ?? 0}, Low {metrics?.low_risk_count ?? 0}</p>
                  <p className="mt-2">Score means: CV {metrics?.avg_cv_score ?? 0}, Job Search {metrics?.avg_job_search_score ?? 0}, Project {metrics?.avg_project_quality_score ?? 0}, Skill Gap {metrics?.avg_skill_gap_score ?? 0}</p>
                </div>
              </section>
            ) : null}

            {activeView === "licensing" ? (
              <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
                <h2 className="text-xl font-semibold text-slate-900">Licensing and Audit Operations</h2>
                <div className="mt-4 grid gap-4 sm:grid-cols-3">
                  <ScoreCard label="Request Count" score={licensing?.request_count ?? 0} hint="Event count for tenant operations." />
                  <ScoreCard label="Analysis Count" score={licensing?.analysis_count ?? 0} hint="Analysis generation count for tenant." />
                  <ScoreCard label="Tenant Size Signal" score={Math.min((licensing?.analysis_count ?? 0) * 10, 100)} hint="Simple workload proxy for licensing tier." />
                </div>
                <p className="mt-4 text-sm text-slate-700">Tenant: {licensing?.tenant_id ?? input.tenant_id}</p>
                <p className="text-sm text-slate-700">Last activity: {licensing?.last_activity_at ? new Date(licensing.last_activity_at).toLocaleString() : "No activity yet"}</p>

                <h3 className="mt-5 text-sm font-semibold uppercase tracking-wider text-slate-600">Recent Events</h3>
                <ul className="mt-2 space-y-2 text-sm text-slate-700">
                  {(events?.items ?? []).slice(0, 8).map((eventItem) => (
                    <li key={eventItem.event_id} className="rounded-xl bg-slate-50 p-3">
                      <p className="font-semibold">{eventItem.event_type}</p>
                      <p>Tenant: {eventItem.tenant_id}, Candidate: {eventItem.candidate_name}</p>
                      <p>{eventItem.details}</p>
                    </li>
                  ))}
                </ul>
              </section>
            ) : null}

            <RecommendationTimeline phases={result.roadmap} />

            <AuditPanel
              generatedAt={result.audit.generated_at}
              model={result.audit.model}
              confidence={result.audit.confidence}
              rationale={result.audit.rationale}
              dashboardSignals={result.dashboard_signals}
              governance={result.governance}
            />

            <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <h2 className="text-xl font-semibold text-slate-900">Agent Core Trace</h2>
              <p className="mt-2 text-sm text-slate-600">
                Planner, tool execution, memory retrieval, and guardrail outcomes for this run.
              </p>
              <div className="mt-4 grid gap-4 md:grid-cols-2">
                <article className="rounded-2xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-600">Planner</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
                    {result.agent_trace.plan_steps.map((step) => (
                      <li key={step}>{step}</li>
                    ))}
                  </ul>
                </article>
                <article className="rounded-2xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-600">Tools and Memory</h3>
                  <p className="mt-2 text-sm text-slate-700">Tools used: {result.agent_trace.tools_used.join(", ")}</p>
                  <p className="mt-2 text-sm text-slate-700">
                    Recent runs in memory: {result.agent_trace.memory_summary.recent_candidate_runs}
                  </p>
                  <p className="mt-1 text-sm text-slate-700">
                    Tenant baseline samples: {result.agent_trace.memory_summary.tenant_baseline_samples}
                  </p>
                  <p className="mt-2 text-sm font-medium text-slate-800">
                    Model fallback: {result.agent_trace.model_fallback ? "Enabled" : "Disabled"}
                  </p>
                  <p className="mt-2 text-sm text-slate-700">
                    Avg tool confidence: {Object.values(result.agent_trace.tool_confidence).length
                      ? (
                          Object.values(result.agent_trace.tool_confidence).reduce((a, b) => a + b, 0) /
                          Object.values(result.agent_trace.tool_confidence).length
                        ).toFixed(2)
                      : "0.00"}
                  </p>
                </article>
              </div>

              {result.agent_trace.iterations.length ? (
                <article className="mt-4 rounded-2xl bg-slate-50 p-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-600">Iteration Trace</h3>
                  <ul className="mt-2 space-y-2 text-sm text-slate-700">
                    {result.agent_trace.iterations.map((iteration) => (
                      <li key={iteration.iteration_index} className="rounded-xl bg-white p-3">
                        <p className="font-semibold">
                          Iteration {iteration.iteration_index} (avg confidence: {iteration.avg_confidence.toFixed(2)})
                        </p>
                        <p>Plan: {iteration.plan_steps.join(", ")}</p>
                        <p>Reflection: {iteration.reflection_notes.join(" | ")}</p>
                      </li>
                    ))}
                  </ul>
                </article>
              ) : null}

              {result.agent_trace.reflection_summary.length ? (
                <article className="mt-4 rounded-2xl bg-cyan-50 p-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-cyan-800">Reflection Summary</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-cyan-900">
                    {result.agent_trace.reflection_summary.map((note) => (
                      <li key={note}>{note}</li>
                    ))}
                  </ul>
                </article>
              ) : null}

              {result.agent_trace.policy_notes.length ? (
                <article className="mt-4 rounded-2xl bg-amber-50 p-4">
                  <h3 className="text-sm font-semibold uppercase tracking-wider text-amber-700">Policy Notes</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-amber-800">
                    {result.agent_trace.policy_notes.map((note) => (
                      <li key={note}>{note}</li>
                    ))}
                  </ul>
                </article>
              ) : null}
            </section>
          </section>
        ) : null}
      </main>
    </div>
  );
}
