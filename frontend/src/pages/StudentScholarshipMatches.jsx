import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useSearchParams, Link } from "react-router-dom";
import {
  Target,
  MapPin,
  Wallet,
  CalendarDays,
  AlertCircle,
  GraduationCap,
  ExternalLink,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { scholarshipService } from "../services/scholarshipService";
import ScholarshipEligibilityBadge from "../components/scholarship/ScholarshipEligibilityBadge";

export default function StudentScholarshipMatches() {
  const [searchParams] = useSearchParams();

  const [studentId, setStudentId] = useState(
    searchParams.get("studentId") || ""
  );
  const [statusFilter, setStatusFilter] = useState("all");

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const students = studentsQuery.data || [];

  const matchesQuery = useQuery({
    queryKey: ["student-scholarship-matches", studentId],
    queryFn: () =>
      scholarshipService.getStudentScholarshipMatches(studentId),
    enabled: Boolean(studentId),
  });

  const matches = matchesQuery.data?.matches || [];
  const statusCounts = {
    all: matches.length,
    eligible: matches.filter((m) => m.status === "eligible").length,
    needs_review: matches.filter((m) => m.status === "needs_review").length,
    not_eligible: matches.filter((m) => m.status === "not_eligible").length,
  };
  const visibleMatches =
    statusFilter === "all"
      ? matches
      : matches.filter((m) => m.status === statusFilter);

  return (
    <div className="space-y-7">
      <div>
        <p className="text-sm font-semibold text-indigo-600">
          SCHOLARSHIP INTELLIGENCE
        </p>

        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Student scholarship matching
        </h1>

        <p className="mt-2 text-sm text-slate-500">
          Evaluate student academic records against available scholarship
          eligibility policies.
        </p>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <label className="mb-2 block text-sm font-semibold text-slate-700">
          Select student
        </label>

        {studentsQuery.isLoading ? (
          <p className="text-sm text-slate-500">
            Loading students...
          </p>
        ) : studentsQuery.isError ? (
          <p className="text-sm text-red-600">
            Could not load students.
          </p>
        ) : (
          <select
            value={studentId}
            onChange={(event) => setStudentId(event.target.value)}
            className="w-full max-w-xl rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none focus:border-indigo-400"
          >
            <option value="">Choose a student...</option>

            {students.map((student) => (
              <option key={student.id} value={student.id}>
                {student.first_name} {student.last_name}
                {student.email ? ` — ${student.email}` : ""}
              </option>
            ))}
          </select>
        )}
      </section>

      {!studentId ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <Target className="mx-auto text-slate-300" size={38} />

          <h2 className="mt-4 font-bold text-slate-800">
            Select a student to begin
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            The matching engine will evaluate the student's available
            records against active scholarships.
          </p>
        </div>
      ) : matchesQuery.isLoading ? (
        <p className="rounded-xl bg-white p-8 text-center text-sm text-slate-500">
          Evaluating scholarships for this student...
        </p>
      ) : matchesQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {matchesQuery.error.response?.data?.detail ||
            "Could not generate scholarship matches."}
        </div>
      ) : (
        <section className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-bold text-slate-900">
                Matching results
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                {matchesQuery.data.total} scholarships evaluated
              </p>
            </div>

            <div className="flex flex-wrap gap-2">
              {[
                ["all", "All"],
                ["eligible", "Eligible"],
                ["needs_review", "Needs review"],
                ["not_eligible", "Not eligible"],
              ].map(([key, label]) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => setStatusFilter(key)}
                  className={`rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                    statusFilter === key
                      ? "bg-indigo-600 text-white"
                      : "bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {label} ({statusCounts[key]})
                </button>
              ))}
            </div>
          </div>

          {visibleMatches.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
              <GraduationCap
                className="mx-auto text-slate-300"
                size={38}
              />

              <h3 className="mt-4 font-bold text-slate-800">
                No scholarships match this filter
              </h3>

              <p className="mt-2 text-sm text-slate-500">
                Try switching the status filter or adding active scholarships.
              </p>
            </div>
          ) : (
            <div className="space-y-5">
              {visibleMatches.map((match) => (
                <ScholarshipMatchCard
                  key={match.scholarship_id}
                  match={match}
                />
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}

function ScholarshipMatchCard({ match }) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <h3 className="text-lg font-bold text-slate-900">
            {match.scholarship_name}
          </h3>

          <p className="mt-1 text-sm text-slate-500">
            {match.provider_name}
          </p>

          <div className="mt-3 flex flex-wrap gap-4 text-xs text-slate-500">
            <span className="flex items-center gap-1.5">
              <MapPin size={14} />
              {match.country || "Country not specified"}
            </span>

            <span className="flex items-center gap-1.5">
              <GraduationCap size={14} />
              <span className="capitalize">
                {match.study_level || "Study level not specified"}
              </span>
            </span>

            <span className="flex items-center gap-1.5">
              <Wallet size={14} />
              {match.award_amount
                ? `${match.award_currency || ""} ${Number(
                    match.award_amount
                  ).toLocaleString("en-IN")}`
                : "Amount not specified"}
            </span>

            <span className="flex items-center gap-1.5">
              <CalendarDays size={14} />
              {match.application_deadline || "No deadline"}
            </span>
          </div>
        </div>

        <ScholarshipEligibilityBadge status={match.status} />
      </div>

      <p className="mt-5 rounded-xl bg-slate-50 p-4 text-sm leading-6 text-slate-600">
        {match.summary}
      </p>

      {match.categories?.length > 0 && (
        <div className="mt-5 space-y-4">
          <h4 className="text-sm font-bold text-slate-800">
            Eligibility breakdown
          </h4>

          {match.categories.map((category) => (
            <div
              key={category.category}
              className="rounded-xl border border-slate-100 p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm font-semibold capitalize text-slate-800">
                  {category.category.replaceAll("_", " ")}
                </p>

                <ScholarshipEligibilityBadge
                  status={category.status}
                />
              </div>

              <div className="mt-3 space-y-4">
                {category.groups.map((group) => (
                  <div
                    key={group.group_id}
                    className="border-t border-slate-100 pt-3"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm font-medium text-slate-700">
                        {group.group_name}
                      </p>

                      <ScholarshipEligibilityBadge
                        status={group.status}
                      />
                    </div>

                    <div className="mt-3 space-y-3">
                      {group.requirements.map((requirement) => (
                        <div
                          key={requirement.requirement_id}
                          className="flex items-start justify-between gap-3"
                        >
                          <div className="min-w-0">
                            <p className="text-xs capitalize text-slate-500">
                              {requirement.requirement_type.replaceAll(
                                "_",
                                " "
                              )}
                            </p>

                            <p className="mt-1 text-sm leading-6 text-slate-700">
                              {requirement.message}
                            </p>

                            {(requirement.observed_score ||
                              requirement.required_score) && (
                              <p className="mt-1 text-xs text-slate-500">
                                Observed:{" "}
                                {requirement.observed_score || "—"}
                                {" · "}
                                Required:{" "}
                                {requirement.required_score || "—"}
                              </p>
                            )}
                          </div>

                          <ScholarshipEligibilityBadge
                            status={requirement.status}
                          />
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {match.warnings?.length > 0 && (
        <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4">
          <p className="flex items-center gap-2 text-sm font-semibold text-amber-800">
            <AlertCircle size={16} />
            Verification warnings
          </p>

          <ul className="mt-2 list-disc space-y-1 pl-5 text-xs leading-5 text-amber-800">
            {match.warnings.map((warning, index) => (
              <li key={index}>{warning}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
        <Link
          to={`/scholarships/${match.scholarship_id}`}
          className="text-sm font-semibold text-indigo-600 hover:text-indigo-800"
        >
          View scholarship details
        </Link>

        {match.application_url && (
          <a
            href={match.application_url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 text-sm font-semibold text-slate-600 hover:text-indigo-600"
          >
            Application page
            <ExternalLink size={15} />
          </a>
        )}
      </div>
    </article>
  );
}