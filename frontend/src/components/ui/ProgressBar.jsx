export default function ProgressBar({ value = 0, max = 100, label, showPercent = true }) {
  const safeMax = max > 0 ? max : 100;
  const pct = Math.max(0, Math.min(100, Math.round((value / safeMax) * 100)));

  return (
    <div className="space-y-1.5">
      {(label || showPercent) && (
        <div className="flex items-center justify-between text-xs text-slate-500">
          <span>{label}</span>
          {showPercent && <span className="tabular-nums font-medium">{pct}%</span>}
        </div>
      )}
      <div className="h-1.5 w-full overflow-hidden rounded-full bg-zinc-200/80">
        <div
          className="h-full rounded-full bg-zinc-800 transition-all duration-300"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
