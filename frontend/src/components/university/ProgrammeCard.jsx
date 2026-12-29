
import { Link } from "react-router-dom";
import { ArrowRight, Clock3, GraduationCap, Wallet } from "lucide-react";

function formatTuition(fee, currency) {
  if (fee === null || fee === undefined) return "Not specified";

  return `${currency || ""} ${Number(fee).toLocaleString()}`.trim();
}

export default function ProgrammeCard({ programme }) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-indigo-200 hover:shadow-sm">
      <div className="flex items-start justify-between gap-3">
        <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
          <GraduationCap size={22} />
        </div>

        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-600">
          {programme.degree_level}
        </span>
      </div>

      <h3 className="mt-4 text-lg font-bold text-slate-900">
        {programme.name}
      </h3>

      <p className="mt-1 text-sm text-slate-500">
        {programme.field_of_study}
      </p>

      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <div className="rounded-xl bg-slate-50 p-3">
          <p className="flex items-center gap-2 text-xs text-slate-500">
            <Clock3 size={14} />
            Duration
          </p>
          <p className="mt-1 text-sm font-semibold text-slate-800">
            {programme.duration_months} months
          </p>
        </div>

        <div className="rounded-xl bg-slate-50 p-3">
          <p className="flex items-center gap-2 text-xs text-slate-500">
            <Wallet size={14} />
            Tuition fee
          </p>
          <p className="mt-1 text-sm font-semibold text-slate-800">
            {formatTuition(programme.tuition_fee, programme.tuition_currency)}
          </p>
        </div>
      </div>

      {programme.delivery_mode && (
        <p className="mt-3 text-xs capitalize text-slate-500">
          Delivery: {programme.delivery_mode.replaceAll("_", " ")}
        </p>
      )}

      <Link
        to={`/programmes/${programme.id}`}
        className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4 text-sm font-semibold text-indigo-600 hover:text-indigo-800"
      >
        View admission requirements
        <ArrowRight size={17} />
      </Link>
    </article>
  );
}
