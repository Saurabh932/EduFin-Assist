import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import {
  AlertCircle,
  CheckCircle2,
  ExternalLink,
  FileText,
  Landmark,
  Loader2,
  Scale,
  Search,
  Sparkles,
  XCircle,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { financeService } from "../services/financeService";
import SegmentedControl from "../components/ui/SegmentedControl";
import { ListSkeleton } from "../components/ui/Skeleton";
import EmptyState from "../components/ui/EmptyState";

const STATUS_BADGE = {
  potential_match: {
    label: "Potential match",
    classes: "bg-emerald-50 text-emerald-700 ring-emerald-200",
    icon: CheckCircle2,
  },
  needs_review: {
    label: "Needs review",
    classes: "bg-amber-50 text-amber-800 ring-amber-200",
    icon: AlertCircle,
  },
  not_match: {
    label: "Not match",
    classes: "bg-red-50 text-red-700 ring-red-200",
    icon: XCircle,
  },
};

function FinanceStatusBadge({ status }) {
  const cfg = STATUS_BADGE[status] || STATUS_BADGE.needs_review;
  const Icon = cfg.icon;
  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ${cfg.classes}`}
    >
      <Icon size={13} />
      {cfg.label}
    </span>
  );
}

function triLabel(value) {
  if (value === true) return "Required";
  if (value === false) return "Not required";
  return "Unknown";
}

export default function StudentLoanComparison() {
  const [searchParams] = useSearchParams();
  const [studentId, setStudentId] = useState(
    searchParams.get("studentId") || ""
  );
  const [form, setForm] = useState({
    loan_amount: "25000",
    currency: "EUR",
    tenure_months: "120",
    target_country: "",
  });
  const [applied, setApplied] = useState({});
  const [statusFilter, setStatusFilter] = useState("all");

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const comparisonQuery = useQuery({
    queryKey: ["loan-comparisons", studentId, applied],
    queryFn: () => financeService.getStudentLoanComparisons(studentId, applied),
    enabled: Boolean(studentId),
  });

  const policyMutation = useMutation({
    mutationFn: () => financeService.analyzeLenderPolicies(studentId, applied),
  });

  const students = studentsQuery.data || [];
  const comparisons = comparisonQuery.data?.comparisons || [];
  const counts = {
    all: comparisons.length,
    potential_match: comparisons.filter((c) => c.status === "potential_match")
      .length,
    needs_review: comparisons.filter((c) => c.status === "needs_review").length,
    not_match: comparisons.filter((c) => c.status === "not_match").length,
  };
  const visible =
    statusFilter === "all"
      ? comparisons
      : comparisons.filter((c) => c.status === statusFilter);

  function handleCompare(event) {
    event.preventDefault();
    if (form.loan_amount.trim() && !form.currency.trim()) return;
    setApplied({
      loan_amount: form.loan_amount.trim() || undefined,
      currency: form.loan_amount.trim() ? form.currency.trim() : undefined,
      tenure_months: form.tenure_months.trim() || undefined,
      target_country: form.target_country.trim() || undefined,
    });
  }

  return (
    <div className="space-y-7">
      <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
        Loan comparison
      </h1>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <form onSubmit={handleCompare} className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
            <div className="xl:col-span-2">
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Student
              </label>
              <select
                value={studentId}
                onChange={(e) => {
                  setStudentId(e.target.value);
                  setStatusFilter("all");
                }}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
              >
                <option value="">Choose a student...</option>
                {students.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.first_name} {s.last_name}
                    {s.email ? ` — ${s.email}` : ""}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Loan amount
              </label>
              <input
                type="number"
                min="1"
                value={form.loan_amount}
                onChange={(e) =>
                  setForm((p) => ({ ...p, loan_amount: e.target.value }))
                }
                placeholder="e.g. 25000"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Currency
              </label>
              <select
                value={form.currency}
                onChange={(e) =>
                  setForm((p) => ({ ...p, currency: e.target.value }))
                }
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
              >
                <option value="EUR">EUR</option>
                <option value="USD">USD</option>
                <option value="GBP">GBP</option>
                <option value="CAD">CAD</option>
                <option value="INR">INR</option>
              </select>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Tenure (months)
              </label>
              <input
                type="number"
                min="1"
                max="360"
                value={form.tenure_months}
                onChange={(e) =>
                  setForm((p) => ({ ...p, tenure_months: e.target.value }))
                }
                placeholder="e.g. 120"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="submit"
              disabled={!studentId}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
            >
              <Search size={15} />
              Compare loans
            </button>
            <button
              type="button"
              disabled={!studentId || policyMutation.isPending}
              onClick={() => policyMutation.mutate()}
              className="inline-flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-sm font-semibold text-indigo-700 hover:bg-indigo-100 disabled:opacity-60"
            >
              {policyMutation.isPending ? (
                <Loader2 size={15} className="animate-spin" />
              ) : (
                <Sparkles size={15} />
              )}
              Analyze lender policies
            </button>
            <button
              type="button"
              onClick={() => {
                setForm({
                  loan_amount: "",
                  currency: "EUR",
                  tenure_months: "",
                  target_country: "",
                });
                setApplied({});
                policyMutation.reset();
              }}
              className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              Clear
            </button>
          </div>
        </form>
      </section>

      {!studentId ? (
        <EmptyState
          icon={Scale}
          title="Select a student to compare loans"
          description="We compare documented lender terms and calculate deterministic EMI ranges without guessing missing values."
        />
      ) : comparisonQuery.isLoading ? (
        <ListSkeleton count={3} />
      ) : comparisonQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {comparisonQuery.error.response?.data?.detail ||
            "Could not compare loan products."}
        </div>
      ) : (
        <section className="space-y-5">
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs text-slate-600">
            {comparisonQuery.data?.disclaimer}
          </div>

          {policyMutation.isError && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {policyMutation.error.response?.data?.detail ||
                "Could not analyze lender policies."}
            </div>
          )}

          {policyMutation.data && (
            <div className="rounded-2xl border border-indigo-200 bg-indigo-50/40 p-5 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
                  <Sparkles size={16} className="text-indigo-600" />
                  Lender policy analysis
                </h3>
                <span className="rounded-full bg-white px-2.5 py-0.5 text-xs font-semibold text-indigo-700 ring-1 ring-indigo-200">
                  {policyMutation.data.analysis_mode === "llm_rag"
                    ? "LLM + RAG"
                    : "Deterministic fallback"}
                </span>
              </div>

              <p className="mt-2.5 text-sm text-slate-700">
                {policyMutation.data.summary}
              </p>

              <div className="mt-4 grid gap-4 md:grid-cols-3">
                {policyMutation.data.key_conditions?.length > 0 && (
                  <div className="rounded-xl bg-white p-3.5 ring-1 ring-slate-200">
                    <p className="text-xs font-bold uppercase tracking-wide text-slate-500">
                      Key conditions
                    </p>
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-700">
                      {policyMutation.data.key_conditions.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {policyMutation.data.risks_and_caveats?.length > 0 && (
                  <div className="rounded-xl bg-white p-3.5 ring-1 ring-amber-200">
                    <p className="text-xs font-bold uppercase tracking-wide text-amber-700">
                      Risks & caveats
                    </p>
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-700">
                      {policyMutation.data.risks_and_caveats.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {policyMutation.data.recommended_documents?.length > 0 && (
                  <div className="rounded-xl bg-white p-3.5 ring-1 ring-slate-200">
                    <p className="flex items-center gap-1 text-xs font-bold uppercase tracking-wide text-slate-500">
                      <FileText size={12} />
                      Recommended documents
                    </p>
                    <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-700">
                      {policyMutation.data.recommended_documents.map(
                        (item, idx) => (
                          <li key={idx}>{item}</li>
                        )
                      )}
                    </ul>
                  </div>
                )}
              </div>

              <p className="mt-3 text-[11px] text-slate-500">
                {policyMutation.data.disclaimer}
              </p>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-bold text-slate-900">
                Comparison results
              </h2>
              <p className="mt-0.5 text-sm text-slate-500">
                {comparisonQuery.data?.total} products evaluated
              </p>
            </div>

            <SegmentedControl
              value={statusFilter}
              onChange={setStatusFilter}
              options={[
                { value: "all", label: "All", count: counts.all },
                { value: "potential_match", label: "Potential match", count: counts.potential_match },
                { value: "needs_review", label: "Needs review", count: counts.needs_review },
                { value: "not_match", label: "Not match", count: counts.not_match },
              ]}
            />
          </div>

          <div className="space-y-4">
            {visible.map((item) => (
              <article
                key={item.loan_product_id}
                className="rounded-2xl border border-slate-200 bg-white p-5 md:p-6"
              >
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="flex min-w-0 gap-3">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                      <Landmark size={20} />
                    </div>
                    <div className="min-w-0">
                      <h3 className="text-lg font-bold text-slate-900">
                        {item.product_name}
                      </h3>
                      <p className="mt-0.5 text-xs text-slate-500">
                        {item.lender_name} · {item.lender_type} ·{" "}
                        {item.target_country || "Any destination"} ·{" "}
                        {item.currency}
                      </p>
                    </div>
                  </div>
                  <FinanceStatusBadge status={item.status} />
                </div>

                <p className="mt-4 rounded-xl bg-slate-50 p-3.5 text-sm text-slate-600">
                  {item.summary}
                </p>

                <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  <Metric
                    label="Interest rate"
                    value={
                      item.interest_rate_min != null ||
                      item.interest_rate_max != null
                        ? `${item.interest_rate_min ?? "—"}% – ${
                            item.interest_rate_max ?? "—"
                          }% (${item.interest_rate_type})`
                        : "Unknown"
                    }
                  />
                  <Metric
                    label="Estimated monthly EMI"
                    value={
                      item.estimated_emi_min != null
                        ? `${item.currency} ${Number(
                            item.estimated_emi_min
                          ).toLocaleString()} – ${Number(
                            item.estimated_emi_max ?? item.estimated_emi_min
                          ).toLocaleString()}`
                        : "Provide matching currency"
                    }
                  />
                  <Metric
                    label="Processing fee"
                    value={
                      item.estimated_processing_fee != null
                        ? `${item.currency} ${Number(
                            item.estimated_processing_fee
                          ).toLocaleString()}`
                        : item.processing_fee_percent != null
                        ? `${item.processing_fee_percent}%`
                        : "Unknown"
                    }
                  />
                  <Metric
                    label="Collateral / Co-applicant"
                    value={`${triLabel(item.collateral_required)} / ${triLabel(
                      item.co_applicant_required
                    )}`}
                  />
                </div>

                {item.checks?.length > 0 && (
                  <div className="mt-4 space-y-2 border-t border-slate-100 pt-4">
                    {item.checks.map((chk, idx) => (
                      <div
                        key={idx}
                        className="flex flex-wrap items-center justify-between gap-2 text-xs"
                      >
                        <div>
                          <span className="font-semibold text-slate-800">
                            {chk.check_name}:
                          </span>{" "}
                          <span className="text-slate-600">{chk.message}</span>
                        </div>
                        <span
                          className={`rounded-full px-2 py-0.5 font-semibold ${
                            chk.status === "satisfied"
                              ? "bg-emerald-50 text-emerald-700"
                              : chk.status === "unmet"
                              ? "bg-red-50 text-red-700"
                              : "bg-amber-50 text-amber-800"
                          }`}
                        >
                          {chk.status.replaceAll("_", " ")}
                        </span>
                      </div>
                    ))}
                  </div>
                )}

                {(item.warnings?.length > 0 ||
                  item.missing_information?.length > 0) && (
                  <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-xs text-amber-800">
                    {item.warnings?.map((w, i) => (
                      <p key={`w-${i}`}>• {w}</p>
                    ))}
                    {item.missing_information?.length > 0 && (
                      <p className="mt-1">
                        <strong>Missing / unknown:</strong>{" "}
                        {item.missing_information.join(", ")}
                      </p>
                    )}
                  </div>
                )}

                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
                  <span>
                    {item.policy_version
                      ? `Policy v${item.policy_version}`
                      : "Unversioned"}
                    {item.effective_date
                      ? ` · Effective ${item.effective_date}`
                      : ""}
                  </span>
                  {item.source_url && (
                    <a
                      href={item.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-semibold text-indigo-600 hover:text-indigo-800"
                    >
                      Policy source <ExternalLink size={12} />
                    </a>
                  )}
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="rounded-xl border border-slate-100 bg-slate-50/70 p-3">
      <p className="text-[11px] font-medium text-slate-500">{label}</p>
      <p className="mt-1 text-xs font-bold text-slate-900">{value}</p>
    </div>
  );
}
