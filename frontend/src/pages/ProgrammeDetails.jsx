
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  CalendarDays,
  Clock3,
  Wallet,
} from "lucide-react";

import { universityService } from "../services/universityService";

function RequirementGroup({ group }) {
  const requirementsQuery = useQuery({
    queryKey: ["requirement-group", group.id],
    queryFn: () => universityService.getRequirements(group.id),
  });

  const requirements = requirementsQuery.data || [];

  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <span className="text-xs font-bold uppercase tracking-wide text-indigo-600">
            {group.category.replaceAll("_", " ")}
          </span>
          <h3 className="mt-1 font-bold text-slate-900">
            {group.group_name}
          </h3>
          {group.description && (
            <p className="mt-2 text-sm text-slate-500">
              {group.description}
            </p>
          )}
        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${
            group.is_active
              ? "bg-emerald-50 text-emerald-700"
              : "bg-slate-100 text-slate-500"
          }`}
        >
          {group.is_active ? "Active" : "Inactive"}
        </span>
      </div>

      {group.source_url && (
        <a
          href={group.source_url}
          target="_blank"
          rel="noreferrer"
          className="mt-3 inline-block text-xs font-medium text-indigo-600 hover:underline"
        >
          View policy source
        </a>
      )}

      {requirementsQuery.isLoading ? (
        <p className="mt-5 text-sm text-slate-500">
          Loading requirements...
        </p>
      ) : requirementsQuery.isError ? (
        <p className="mt-5 text-sm text-red-600">
          Could not load requirements.
        </p>
      ) : requirements.length === 0 ? (
        <p className="mt-5 text-sm text-slate-500">
          No individual requirements configured.
        </p>
      ) : (
        <div className="mt-5 space-y-3 border-t border-slate-100 pt-4">
          {requirements.map((requirement) => (
            <div
              key={requirement.id}
              className="rounded-lg bg-slate-50 p-4"
            >
              <p className="text-xs font-semibold uppercase text-slate-500">
                {requirement.requirement_type.replaceAll("_", " ")}
              </p>

              {requirement.qualification && (
                <p className="mt-1 text-sm font-semibold text-slate-800">
                  {requirement.qualification}
                </p>
              )}

              <div className="mt-2 flex flex-wrap gap-x-5 gap-y-2 text-xs text-slate-600">
                {requirement.grading_system && (
                  <span>Grading: {requirement.grading_system}</span>
                )}

                {requirement.minimum_score !== null &&
                  requirement.minimum_score !== undefined && (
                    <span>
                      Minimum score: {requirement.minimum_score}
                      {requirement.maximum_score
                        ? ` / ${requirement.maximum_score}`
                        : ""}
                    </span>
                  )}

                {requirement.language_test_type && (
                  <span>
                    Test: {requirement.language_test_type.replaceAll("_", " ")}
                  </span>
                )}

                {requirement.language_score_format && (
                  <span>
                    Format: {requirement.language_score_format.replaceAll("_", " ")}
                  </span>
                )}
              </div>

              {(requirement.minimum_listening_score !== null ||
                requirement.minimum_reading_score !== null ||
                requirement.minimum_writing_score !== null ||
                requirement.minimum_speaking_score !== null) && (
                <div className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-600 sm:grid-cols-4">
                  {[
                    ["Listening", requirement.minimum_listening_score],
                    ["Reading", requirement.minimum_reading_score],
                    ["Writing", requirement.minimum_writing_score],
                    ["Speaking", requirement.minimum_speaking_score],
                  ]
                    .filter(([, score]) => score !== null && score !== undefined)
                    .map(([label, score]) => (
                      <p key={label}>
                        {label}: <strong>{score}</strong>
                      </p>
                    ))}
                </div>
              )}

              {requirement.description && (
                <p className="mt-3 text-sm text-slate-500">
                  {requirement.description}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </article>
  );
}

export default function ProgrammeDetails() {
  const { programmeId } = useParams();

  const programmeQuery = useQuery({
    queryKey: ["programme", programmeId],
    queryFn: () => universityService.getProgramme(programmeId),
  });

  const groupsQuery = useQuery({
    queryKey: ["programme-requirement-groups", programmeId],
    queryFn: () => universityService.getRequirementGroups(programmeId),
  });

  const programme = programmeQuery.data;
  const groups = groupsQuery.data || [];

  if (programmeQuery.isLoading) {
    return <p className="text-sm text-slate-500">Loading programme...</p>;
  }

  if (programmeQuery.isError || !programme) {
    return (
      <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
        Programme could not be found.
      </div>
    );
  }

  const tuition =
    programme.tuition_fee === null
      ? "Not specified"
      : `${programme.tuition_currency || ""} ${Number(
          programme.tuition_fee
        ).toLocaleString()}`.trim();

  return (
    <div className="space-y-7">
      <Link
        to={`/universities/${programme.university_id}`}
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to university
      </Link>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 md:p-7">
        <div className="flex items-start gap-4">
          <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
            <BookOpen size={25} />
          </div>

          <div>
            <p className="text-xs font-bold uppercase tracking-wide text-indigo-600">
              Programme details
            </p>
            <h1 className="mt-2 text-2xl font-bold text-slate-900">
              {programme.name}
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              {programme.field_of_study} · {programme.degree_level}
            </p>
          </div>
        </div>

        {programme.description && (
          <p className="mt-6 text-sm leading-7 text-slate-600">
            {programme.description}
          </p>
        )}

        <div className="mt-7 grid gap-4 border-t border-slate-100 pt-6 sm:grid-cols-3">
          <ProgrammeInfo
            icon={Clock3}
            label="Duration"
            value={`${programme.duration_months} months`}
          />
          <ProgrammeInfo
            icon={Wallet}
            label="Tuition fee"
            value={tuition}
          />
          <ProgrammeInfo
            icon={CalendarDays}
            label="Delivery mode"
            value={programme.delivery_mode || "Not specified"}
          />
        </div>
      </section>

      <section className="space-y-5">
        <div>
          <h2 className="text-xl font-bold text-slate-900">
            Admission requirements
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            Alternative requirement groups and their individual conditions.
          </p>
        </div>

        {groupsQuery.isLoading ? (
          <p className="text-sm text-slate-500">
            Loading admission requirements...
          </p>
        ) : groupsQuery.isError ? (
          <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
            Could not load admission requirements.
          </div>
        ) : groups.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
            No admission requirements have been configured.
          </div>
        ) : (
          <div className="space-y-4">
            {groups.map((group) => (
              <RequirementGroup key={group.id} group={group} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function ProgrammeInfo({ icon: Icon, label, value }) {
  return (
    <div className="rounded-xl bg-slate-50 p-4">
      <div className="flex items-center gap-2 text-xs text-slate-500">
        <Icon size={15} />
        {label}
      </div>
      <p className="mt-2 text-sm font-bold capitalize text-slate-800">
        {value}
      </p>
    </div>
  );
}
