import { DashboardSignals, GovernanceSignals } from "@/lib/types";

interface AuditPanelProps {
  generatedAt: string;
  model: string;
  confidence: string;
  rationale: string[];
  dashboardSignals: DashboardSignals;
  governance: GovernanceSignals;
}

export default function AuditPanel({
  generatedAt,
  model,
  confidence,
  rationale,
  dashboardSignals,
  governance,
}: AuditPanelProps) {
  return (
    <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
      <h2 className="text-xl font-semibold text-slate-900">Transparency and Audit Panel</h2>
      <p className="mt-2 text-sm text-slate-600">
        Generated at {new Date(generatedAt).toLocaleString()} using model source: {model}.
      </p>
      <p className="mt-1 text-sm text-slate-700">Confidence: {confidence.toUpperCase()}</p>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <article className="rounded-2xl bg-slate-50 p-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-600">Dashboard Signals</h3>
          <ul className="mt-2 space-y-2 text-sm text-slate-700">
            <li>User: {dashboardSignals.user_dashboard}</li>
            <li>HR Consultant: {dashboardSignals.hr_consultant_dashboard}</li>
            <li>Super Admin: {dashboardSignals.super_admin_dashboard}</li>
            <li>Licensing: {dashboardSignals.licensing_dashboard}</li>
          </ul>
        </article>

        <article className="rounded-2xl bg-slate-50 p-4">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-600">Part C Pillars</h3>
          <ul className="mt-2 space-y-2 text-sm text-slate-700">
            <li>Governance: {governance.transparency}</li>
            <li>Workers: {governance.workers}</li>
            <li>Community: {governance.community}</li>
            <li>Environment: {governance.environment}</li>
            <li>Customers: {governance.customers}</li>
            <li>Sustainability: {governance.sustainability}</li>
          </ul>
        </article>
      </div>

      <article className="mt-4 rounded-2xl bg-slate-900 p-4 text-slate-100">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300">Reason Trace</h3>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-100">
          {rationale.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </article>
    </section>
  );
}
