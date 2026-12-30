export default function StatCard({ title, value }) {
  return (
    <div className="flex items-baseline justify-between gap-3 rounded-2xl bg-white px-5 py-4">
      <p className="text-sm font-medium text-slate-500">{title}</p>
      <span className="text-2xl font-semibold tabular-nums tracking-tight text-slate-900">
        {value}
      </span>
    </div>
  );
}
