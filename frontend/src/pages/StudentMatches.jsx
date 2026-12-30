
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import {
  Search,
  SlidersHorizontal,
  Target,
  AlertCircle,
  MapPin,
  GraduationCap,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { universityService } from "../services/universityService";
import EligibilityBadge from "../components/university/EligibilityBadge";

export default function StudentMatches() {
  const [searchParams] = useSearchParams();

  const [studentId, setStudentId] = useState(
    searchParams.get("studentId") || ""
  );

  const [filters, setFilters] = useState({
    country: "",
    degree_level: "",
    field_of_study: "",
    max_tuition_fee: "",
    tuition_currency: "",
  });

  const [appliedFilters, setAppliedFilters] = useState({});
  const [statusFilter, setStatusFilter] = useState("all");

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const students = studentsQuery.data || [];

  const matchesQuery = useQuery({
    queryKey: ["student-matches", studentId, appliedFilters],
    queryFn: () =>
      universityService.getStudentMatches(studentId, appliedFilters),
    enabled: Boolean(studentId),
  });

  const matches = matchesQuery.data?.matches || [];
  const statusCounts = {
    all: matches.length,
    eligible: matches.filter((m) => m.eligibility.status === "eligible").length,
    needs_review: matches.filter((m) => m.eligibility.status === "needs_review").length,
    not_eligible: matches.filter((m) => m.eligibility.status === "not_eligible").length,
  };
  const visibleMatches =
    statusFilter === "all"
      ? matches
      : matches.filter((m) => m.eligibility.status === statusFilter);

  function updateFilter(event) {
    const { name, value } = event.target;
    setFilters((current) => ({
      ...current,
      [name]: value,
    }));
  }

  function applyFilters(event) {
    event.preventDefault();

    if (
        filters.max_tuition_fee.trim() &&
        (
            Number(filters.max_tuition_fee) <= 0 ||
            !filters.tuition_currency.trim()
        )
        ) {
        return;
        }

    setAppliedFilters({
      country: filters.country.trim() || undefined,
      degree_level: filters.degree_level.trim() || undefined,
      field_of_study: filters.field_of_study.trim() || undefined,
      max_tuition_fee: filters.max_tuition_fee.trim() || undefined,
      tuition_currency: filters.tuition_currency.trim() || undefined,
    });
  }

  function clearFilters() {
    const emptyFilters = {
      country: "",
      degree_level: "",
      field_of_study: "",
      max_tuition_fee: "",
      tuition_currency: "",
    };

    setFilters(emptyFilters);
    setAppliedFilters({});
  }

  return (
    <div className="space-y-7">
      <div>
        <p className="text-sm font-semibold text-indigo-600">
          UNIVERSITY INTELLIGENCE
        </p>
        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Student programme matching
        </h1>
        <p className="mt-2 text-sm text-slate-500">
          Compare programmes against a student's recorded academic and
          language qualifications.
        </p>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <label className="mb-2 block text-sm font-semibold text-slate-700">
          Select student
        </label>

        {studentsQuery.isLoading ? (
          <p className="text-sm text-slate-500">Loading students...</p>
        ) : studentsQuery.isError ? (
          <p className="text-sm text-red-600">Could not load students.</p>
        ) : (
          <select
            value={studentId}
            onChange={(event) => {
              setStudentId(event.target.value);
              setAppliedFilters({});
            }}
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

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="mb-5 flex items-center gap-3">
          <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
            <SlidersHorizontal size={20} />
          </div>
          <div>
            <h2 className="font-bold text-slate-900">Matching filters</h2>
            <p className="mt-1 text-xs text-slate-500">
              Narrow down programmes by destination, degree and tuition.
            </p>
          </div>
        </div>

        <form onSubmit={applyFilters}>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            <FilterInput
              label="Country"
              name="country"
              value={filters.country}
              onChange={updateFilter}
              placeholder="e.g. Germany"
            />

            <div>
              <label className="mb-2 block text-xs font-semibold text-slate-600">
                Degree level
              </label>
              <select
                name="degree_level"
                value={filters.degree_level}
                onChange={updateFilter}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400"
              >
                <option value="">All levels</option>
                <option value="bachelors">Bachelor's</option>
                <option value="masters">Master's</option>
                <option value="phd">PhD</option>
                <option value="diploma">Diploma</option>
              </select>
            </div>

            <FilterInput
              label="Field of study"
              name="field_of_study"
              value={filters.field_of_study}
              onChange={updateFilter}
              placeholder="e.g. Computer Science"
            />

            <FilterInput
              label="Maximum tuition fee"
              name="max_tuition_fee"
              type="number"
              value={filters.max_tuition_fee}
              onChange={updateFilter}
              placeholder="e.g. 20000"
            />

            <div>
              <label className="mb-2 block text-xs font-semibold text-slate-600">
                Tuition currency
              </label>
              <select
                name="tuition_currency"
                value={filters.tuition_currency}
                onChange={updateFilter}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400"
              >
                <option value="">Select currency</option>
                <option value="EUR">EUR</option>
                <option value="CAD">CAD</option>
                <option value="GBP">GBP</option>
                <option value="USD">USD</option>
                <option value="INR">INR</option>
              </select>
            </div>
          </div>

          {filters.max_tuition_fee && !filters.tuition_currency && (
            <p className="mt-3 flex items-center gap-2 text-xs text-amber-700">
              <AlertCircle size={14} />
              Select a currency when setting a maximum tuition fee.
            </p>
          )}

          <div className="mt-5 flex flex-wrap gap-3">
            <button
              type="submit"
              disabled={
                !studentId ||
                (Boolean(filters.max_tuition_fee) &&
                  !filters.tuition_currency)
              }
              className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700"
            >
              <Search size={16} />
              Find matching programmes
            </button>

            <button
              type="button"
              onClick={clearFilters}
              className="rounded-xl border border-slate-200 px-5 py-3 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              Clear filters
            </button>
          </div>
        </form>
      </section>

      {!studentId ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <Target className="mx-auto text-slate-300" size={38} />
          <h2 className="mt-4 font-bold text-slate-800">
            Select a student to begin
          </h2>
          <p className="mt-2 text-sm text-slate-500">
            Programme matching uses the student's academic and language
            records.
          </p>
        </div>
      ) : matchesQuery.isLoading ? (
        <p className="rounded-xl bg-white p-8 text-center text-sm text-slate-500">
          Evaluating student against available programmes...
        </p>
      ) : matchesQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {matchesQuery.error.response?.data?.detail ||
            "Could not generate programme matches."}
        </div>
      ) : (
        <section className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-bold text-slate-900">
                Matching results
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                {matchesQuery.data.total_matches} programmes evaluated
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
              <GraduationCap className="mx-auto text-slate-300" size={38} />
              <h3 className="mt-4 font-bold text-slate-800">
                No matching programmes found
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                Try removing some filters or changing the selected student.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {visibleMatches.map((match) => (
                <MatchCard key={match.eligibility.programme_id} match={match} />
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}

function FilterInput({
  label,
  name,
  value,
  onChange,
  placeholder,
  type = "text",
}) {
  return (
    <div>
      <label className="mb-2 block text-xs font-semibold text-slate-600">
        {label}
      </label>
      <input
        type={type}
        name={name}
        value={value}
        onChange={onChange}
        min={type === "number" ? "0" : undefined}
        placeholder={placeholder}
        className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 text-sm outline-none focus:border-indigo-400"
      />
    </div>
  );
}

function MatchCard({ match }) {
  const eligibility = match.eligibility;

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 md:p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex min-w-0 gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-sm font-bold text-indigo-700">
            #{match.rank}
          </div>

          <div className="min-w-0">
            <h3 className="text-lg font-bold text-slate-900">
              {eligibility.programme_name}
            </h3>
            <p className="mt-1 flex items-center gap-2 text-sm text-slate-500">
              <MapPin size={15} />
              {eligibility.university_name}
            </p>
          </div>
        </div>

        <EligibilityBadge status={eligibility.status} />
      </div>

      <p className="mt-5 rounded-xl bg-slate-50 p-4 text-sm leading-6 text-slate-600">
        {eligibility.summary}
      </p>

      {eligibility.categories?.length > 0 && (
        <div className="mt-5 space-y-4">
          <h4 className="text-sm font-bold text-slate-800">
            Eligibility breakdown
          </h4>

          {eligibility.categories.map((category) => (
            <div
              key={category.category}
              className="rounded-xl border border-slate-100 p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm font-semibold capitalize text-slate-800">
                  {category.category.replaceAll("_", " ")}
                </p>
                <EligibilityBadge status={category.status} />
              </div>

              <div className="mt-3 space-y-3">
                {category.groups.map((group) => (
                  <div key={group.group_id} className="border-t border-slate-100 pt-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="text-sm font-medium text-slate-700">
                        {group.group_name}
                      </p>
                      <EligibilityBadge status={group.status} />
                    </div>

                    {group.requirements.map((requirement) => (
                      <div
                        key={requirement.requirement_id}
                        className="mt-3 flex items-start justify-between gap-3"
                      >
                        <div className="min-w-0">
                          <p className="text-xs capitalize text-slate-500">
                            {requirement.requirement_type.replaceAll("_", " ")}
                          </p>
                          <p className="mt-1 text-sm text-slate-700">
                            {requirement.message}
                          </p>

                          {(requirement.observed_score ||
                            requirement.required_score) && (
                            <p className="mt-1 text-xs text-slate-500">
                              Observed: {requirement.observed_score || "—"}
                              {" · "}
                              Required: {requirement.required_score || "—"}
                            </p>
                          )}
                        </div>

                        <EligibilityBadge status={requirement.status} />
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {eligibility.warnings?.length > 0 && (
        <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4">
          <p className="flex items-center gap-2 text-sm font-semibold text-amber-800">
            <AlertCircle size={16} />
            Verification warnings
          </p>

          <ul className="mt-2 list-disc space-y-1 pl-5 text-xs leading-5 text-amber-800">
            {eligibility.warnings.map((warning, index) => (
              <li key={index}>{warning}</li>
            ))}
          </ul>
        </div>
      )}
    </article>
  );
}
