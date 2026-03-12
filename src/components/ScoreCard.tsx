interface ScoreCardProps {
  label: string;
  score: number;
  hint: string;
}

function getTone(score: number): { ring: string; text: string; bg: string } {
  if (score >= 75) {
    return {
      ring: "ring-emerald-400/40",
      text: "text-emerald-900",
      bg: "from-emerald-100 to-emerald-50",
    };
  }

  if (score >= 55) {
    return {
      ring: "ring-amber-400/40",
      text: "text-amber-900",
      bg: "from-amber-100 to-amber-50",
    };
  }

  return {
    ring: "ring-rose-400/40",
    text: "text-rose-900",
    bg: "from-rose-100 to-rose-50",
  };
}

export default function ScoreCard({ label, score, hint }: ScoreCardProps) {
  const tone = getTone(score);

  return (
    <article className={`rounded-2xl bg-gradient-to-br ${tone.bg} p-4 ring-1 ${tone.ring}`}>
      <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{label}</p>
      <p className={`mt-2 text-4xl font-bold ${tone.text}`}>{score}</p>
      <p className="mt-2 text-sm text-slate-700">{hint}</p>
    </article>
  );
}
