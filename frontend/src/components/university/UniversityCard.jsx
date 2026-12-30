
import { Link } from "react-router-dom";
import { ArrowRight, Building2, MapPin, Globe } from "lucide-react";

export default function UniversityCard({ university }) {
  return (
    <article className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
          <Building2 size={22} />
        </div>

        {university.institution_type && (
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium capitalize text-slate-600">
            {university.institution_type}
          </span>
        )}
      </div>

      <h3 className="mt-4 text-lg font-bold text-slate-900">
        {university.name}
      </h3>

      <div className="mt-3 space-y-2 text-sm text-slate-500">
        <p className="flex items-center gap-2">
          <MapPin size={15} className="shrink-0" />
          {[university.city, university.country].filter(Boolean).join(", ")}
        </p>

        {university.website_url && (
          <p className="flex items-center gap-2 truncate">
            <Globe size={15} className="shrink-0" />
            <a
              href={university.website_url}
              target="_blank"
              rel="noreferrer"
              className="truncate hover:text-indigo-600"
            >
              Official website
            </a>
          </p>
        )}
      </div>

      {university.description && (
        <p className="mt-3 line-clamp-2 text-sm leading-6 text-slate-600">
          {university.description}
        </p>
      )}

      <Link
        to={`/universities/${university.id}`}
        className="mt-auto flex items-center justify-between border-t border-slate-100 pt-4 text-sm font-semibold text-indigo-600 hover:text-indigo-800"
      >
        View university
        <ArrowRight size={17} />
      </Link>
    </article>
  );
}
