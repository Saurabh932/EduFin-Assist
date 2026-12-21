const styles = {
  uploaded: "bg-slate-100 text-slate-700",
  processing: "bg-blue-100 text-blue-700",
  parsed: "bg-cyan-100 text-cyan-700",
  extracted: "bg-indigo-100 text-indigo-700",
  review_required: "bg-amber-100 text-amber-800",
  approved: "bg-emerald-100 text-emerald-700",
  corrected: "bg-violet-100 text-violet-700",
  rejected: "bg-red-100 text-red-700",
  failed: "bg-red-100 text-red-700",
};

export default function StatusBadge({ status }) {
  const normalized = status?.toLowerCase() || "unknown";

  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
        styles[normalized] || "bg-slate-100 text-slate-600"
      }`}
    >
      {normalized.replaceAll("_", " ")}
    </span>
  );
}