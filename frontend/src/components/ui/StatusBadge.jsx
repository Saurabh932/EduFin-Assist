const styles = {
  uploaded: "bg-slate-100 text-slate-700 ring-slate-200",
  processing: "bg-blue-50 text-blue-700 ring-blue-200",
  parsed: "bg-cyan-50 text-cyan-700 ring-cyan-200",
  extracted: "bg-indigo-50 text-indigo-700 ring-indigo-200",
  review_required: "bg-amber-50 text-amber-800 ring-amber-200",
  approved: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  corrected: "bg-violet-50 text-violet-700 ring-violet-200",
  rejected: "bg-red-50 text-red-700 ring-red-200",
  failed: "bg-red-50 text-red-700 ring-red-200",
};

export default function StatusBadge({ status }) {
  const normalized = status?.toLowerCase() || "unknown";

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ring-1 ${
        styles[normalized] || "bg-slate-100 text-slate-600 ring-slate-200"
      }`}
    >
      {normalized.replaceAll("_", " ")}
    </span>
  );
}