import { RoadmapPhase } from "@/lib/types";

interface RecommendationTimelineProps {
  phases: RoadmapPhase[];
}

export default function RecommendationTimeline({ phases }: RecommendationTimelineProps) {
  return (
    <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-5 flex items-center justify-between">
        <h2 className="text-xl font-semibold text-slate-900">Improvement Roadmap</h2>
        <span className="rounded-full bg-cyan-100 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-cyan-900">
          90 Day Plan
        </span>
      </div>
      <div className="space-y-4">
        {phases.map((phase) => (
          <article key={phase.phase} className="rounded-2xl border border-slate-200 p-4">
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-base font-semibold text-slate-900">{phase.phase}</h3>
              <span className="rounded-full bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600">
                {phase.timeline}
              </span>
            </div>
            <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-700">
              {phase.actions.map((action) => (
                <li key={action}>{action}</li>
              ))}
            </ul>
            <p className="mt-3 text-sm font-medium text-slate-800">Expected outcome: {phase.expected_outcome}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
