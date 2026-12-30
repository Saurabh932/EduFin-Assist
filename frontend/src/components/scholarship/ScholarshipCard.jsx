import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  CalendarDays,
  GraduationCap,
  MapPin,
  Wallet,
} from "lucide-react";

export default function ScholarshipCard({ scholarship }) {
  const deadline = scholarship.application_deadline
    ? new Date(`${scholarship.application_deadline}T00:00:00`).toLocaleDateString(
        "en-IN",
        { day: "numeric", month: "short", year: "numeric" }
      )
    : "Not specified";

  return (
    <article className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
          <GraduationCap size={23} />
        </div>

        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-600">
          {scholarship.funding_type || "Funding"}
        </span>
      </div>

      <h3 className="mt-5 text-lg font-bold text-slate-900">
        {scholarship.name}
      </h3>

      <p className="mt-1 text-sm text-slate-500">
        {scholarship.provider_name}
      </p>

      {scholarship.description && (
        <p className="mt-4 line-clamp-3 text-sm leading-6 text-slate-600">
          {scholarship.description}
        </p>
      )}

      <div className="mt-5 space-y-3 border-t border-slate-100 pt-4">
        <Info icon={MapPin}>
          {scholarship.country || "Country not specified"}
        </Info>

        <Info icon={GraduationCap}>
          <span className="capitalize">
            {scholarship.study_level || "Study level not specified"}
          </span>
        </Info>

        <Info icon={Wallet}>
          {scholarship.award_amount
            ? `${scholarship.award_currency || ""} ${Number(
                scholarship.award_amount
              ).toLocaleString("en-IN")}`
            : "Award amount not specified"}
        </Info>

        <Info icon={CalendarDays}>
          Deadline: {deadline}
        </Info>
      </div>

      <div className="mt-auto pt-5">
        <Link
          to={`/scholarships/${scholarship.id}`}
          className="flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700"
        >
          View scholarship
          <ArrowUpRight size={16} />
        </Link>
      </div>
    </article>
  );
}

function Info({ icon: Icon, children }) {
  return (
    <div className="flex items-center gap-2 text-sm text-slate-600">
      <Icon size={16} className="shrink-0 text-slate-400" />
      <span>{children}</span>
    </div>
  );
}