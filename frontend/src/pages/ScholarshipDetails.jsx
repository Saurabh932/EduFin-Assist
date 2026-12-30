import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  CalendarDays,
  ExternalLink,
  GraduationCap,
  MapPin,
  Wallet,
  ShieldCheck,
} from "lucide-react";

import { scholarshipService } from "../services/scholarshipService";
import ScholarshipRequirementGroup from "../components/scholarship/ScholarshipRequirementGroup";

export default function ScholarshipDetails() {
  const { scholarshipId } = useParams();

  const scholarshipQuery = useQuery({
    queryKey: ["scholarship", scholarshipId],
    queryFn: () => scholarshipService.getScholarship(scholarshipId),
  });

  const groupsQuery = useQuery({
    queryKey: ["scholarship-requirement-groups", scholarshipId],
    queryFn: () =>
      scholarshipService.getRequirementGroups(scholarshipId),
  });

  const scholarship = scholarshipQuery.data;
  const groups = groupsQuery.data || [];

  if (scholarshipQuery.isLoading) {
    return (
      <p className="text-sm text-slate-500">
        Loading scholarship...
      </p>
    );
  }

  if (scholarshipQuery.isError || !scholarship) {
    return (
      <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
        Scholarship could not be found.
      </div>
    );
  }

  const deadline = scholarship.application_deadline
    ? new Date(
        `${scholarship.application_deadline}T00:00:00`
      ).toLocaleDateString("en-IN", {
        day: "numeric",
        month: "long",
        year: "numeric",
      })
    : "Not specified";

  return (
    <div className="space-y-7">
      <Link
        to="/scholarships"
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to scholarships
      </Link>

      <section className="rounded-2xl border border-slate-200 bg-white p-7">
        <div className="flex flex-wrap items-start gap-5">
          <div className="rounded-2xl bg-indigo-50 p-4 text-indigo-600">
            <GraduationCap size={34} />
          </div>

          <div className="min-w-0 flex-1">
            <p className="text-xs font-bold uppercase tracking-wide text-indigo-600">
              Scholarship profile
            </p>

            <h1 className="mt-2 text-2xl font-bold text-slate-900 md:text-3xl">
              {scholarship.name}
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              {scholarship.provider_name}
            </p>

            <div className="mt-4 flex flex-wrap gap-4 text-sm text-slate-500">
              <span className="flex items-center gap-2">
                <MapPin size={16} />
                {scholarship.country || "Country not specified"}
              </span>

              <span className="flex items-center gap-2 capitalize">
                <GraduationCap size={16} />
                {scholarship.study_level || "Study level not specified"}
              </span>
            </div>
          </div>

          <span className="rounded-full bg-indigo-50 px-3 py-1.5 text-xs font-semibold capitalize text-indigo-700">
            {scholarship.funding_type || "Funding"}
          </span>
        </div>

        {scholarship.description && (
          <p className="mt-7 border-t border-slate-100 pt-5 text-sm leading-7 text-slate-600">
            {scholarship.description}
          </p>
        )}
      </section>

      <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <DetailCard
          icon={Wallet}
          label="Award amount"
          value={
            scholarship.award_amount
              ? `${scholarship.award_currency || ""} ${Number(
                  scholarship.award_amount
                ).toLocaleString("en-IN")}`
              : "Not specified"
          }
        />

        <DetailCard
          icon={CalendarDays}
          label="Application deadline"
          value={deadline}
        />

        <DetailCard
          icon={ShieldCheck}
          label="Policy verification"
          value={
            scholarship.last_verified_at
              ? `Verified ${new Date(
                  scholarship.last_verified_at
                ).toLocaleDateString("en-IN")}`
              : "Verification pending"
          }
        />
      </section>

      {scholarship.application_url && (
        <a
          href={scholarship.application_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          Visit application page
          <ExternalLink size={16} />
        </a>
      )}

      <section className="space-y-5">
        <div>
          <h2 className="text-xl font-bold text-slate-900">
            Eligibility requirements
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Review the scholarship's configured eligibility policies.
          </p>
        </div>

        {groupsQuery.isLoading ? (
          <p className="text-sm text-slate-500">
            Loading eligibility requirements...
          </p>
        ) : groupsQuery.isError ? (
          <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
            Could not load scholarship requirements.
          </div>
        ) : groups.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
            No eligibility requirements have been configured yet.
          </div>
        ) : (
          <div className="space-y-4">
            {groups.map((group) => (
              <ScholarshipRequirementGroup
                key={group.id}
                group={group}
              />
            ))}
          </div>
        )}
      </section>

      {scholarship.source_url && (
        <p className="text-xs text-slate-500">
          Scholarship source:{" "}
          <a
            href={scholarship.source_url}
            target="_blank"
            rel="noreferrer"
            className="font-semibold text-indigo-600 hover:underline"
          >
            Official policy source
          </a>
        </p>
      )}
    </div>
  );
}

function DetailCard({ icon: Icon, label, value }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="flex items-center gap-2 text-slate-400">
        <Icon size={18} />
        <span className="text-xs font-semibold">{label}</span>
      </div>

      <p className="mt-3 text-lg font-bold text-slate-900">
        {value}
      </p>
    </div>
  );
}