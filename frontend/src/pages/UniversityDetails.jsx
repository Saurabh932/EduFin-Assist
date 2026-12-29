
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, Building2, Globe, MapPin } from "lucide-react";

import { universityService } from "../services/universityService";
import ProgrammeCard from "../components/university/ProgrammeCard";

export default function UniversityDetails() {
  const { universityId } = useParams();

  const universityQuery = useQuery({
    queryKey: ["university", universityId],
    queryFn: () => universityService.getUniversity(universityId),
  });

  const programmesQuery = useQuery({
    queryKey: ["university-programmes", universityId],
    queryFn: () => universityService.getProgrammes(universityId),
  });

  const university = universityQuery.data;
  const programmes = programmesQuery.data || [];

  if (universityQuery.isLoading) {
    return <p className="text-sm text-slate-500">Loading university...</p>;
  }

  if (universityQuery.isError || !university) {
    return (
      <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
        University could not be found.
      </div>
    );
  }

  return (
    <div className="space-y-7">
      <Link
        to="/universities"
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to universities
      </Link>

      <section className="rounded-2xl border border-slate-200 bg-white p-7">
        <div className="flex flex-wrap items-start gap-5">
          <div className="rounded-2xl bg-indigo-50 p-4 text-indigo-600">
            <Building2 size={34} />
          </div>

          <div className="min-w-0 flex-1">
            <p className="text-xs font-bold uppercase tracking-wide text-indigo-600">
              University profile
            </p>
            <h1 className="mt-2 text-2xl font-bold text-slate-900 md:text-3xl">
              {university.name}
            </h1>

            <div className="mt-3 flex flex-wrap gap-4 text-sm text-slate-500">
              <span className="flex items-center gap-2">
                <MapPin size={16} />
                {[university.city, university.country]
                  .filter(Boolean)
                  .join(", ")}
              </span>

              {university.website_url && (
                <a
                  href={university.website_url}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-2 text-indigo-600 hover:text-indigo-800"
                >
                  <Globe size={16} />
                  Official website
                </a>
              )}
            </div>
          </div>

          {university.institution_type && (
            <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-semibold capitalize text-slate-600">
              {university.institution_type}
            </span>
          )}
        </div>

        {university.description && (
          <p className="mt-7 border-t border-slate-100 pt-5 text-sm leading-7 text-slate-600">
            {university.description}
          </p>
        )}
      </section>

      <section className="space-y-5">
        <div>
          <h2 className="text-xl font-bold text-slate-900">
            Available programmes
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            {programmes.length} programmes listed at this university.
          </p>
        </div>

        {programmesQuery.isLoading ? (
          <p className="text-sm text-slate-500">Loading programmes...</p>
        ) : programmesQuery.isError ? (
          <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
            Could not load programmes.
          </div>
        ) : programmes.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
            No programmes have been added yet.
          </div>
        ) : (
          <div className="grid gap-5 md:grid-cols-2">
            {programmes.map((programme) => (
              <ProgrammeCard key={programme.id} programme={programme} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
