import { CheckCircle2, XCircle, AlertCircle } from "lucide-react";

const styles = {
  eligible: {
    label: "Eligible",
    className: "bg-emerald-50 text-emerald-700",
    Icon: CheckCircle2,
  },
  not_eligible: {
    label: "Not eligible",
    className: "bg-red-50 text-red-700",
    Icon: XCircle,
  },
  needs_review: {
    label: "Needs review",
    className: "bg-amber-50 text-amber-700",
    Icon: AlertCircle,
  },
};

export default function ScholarshipEligibilityBadge({ status }) {
  const config = styles[status] || styles.needs_review;
  const { Icon } = config;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold ${config.className}`}
    >
      <Icon size={14} />
      {config.label}
    </span>
  );
}