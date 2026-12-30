import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import {
  AlertCircle,
  CheckCircle2,
  Clock3,
  GitBranch,
  Play,
  ShieldCheck,
  XCircle,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { assessmentService } from "../services/assessmentService";
import { useToast } from "../components/ui/ToastProvider";
import Stepper from "../components/ui/Stepper";

const STATUS_STYLE = {
  completed: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  approved: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  awaiting_review: "bg-amber-50 text-amber-800 ring-amber-200",
  rejected: "bg-red-50 text-red-700 ring-red-200",
  failed: "bg-red-50 text-red-700 ring-red-200",
  skipped: "bg-slate-100 text-slate-500 ring-slate-200",
  running: "bg-blue-50 text-blue-700 ring-blue-200",
};

function Badge({ status }) {
  const cls = STATUS_STYLE[status] || "bg-slate-100 text-slate-600 ring-slate-200";
  return (
    <span
      className={`inline-flex shrink-0 items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ring-1 ${cls}`}
    >
      {(status || "unknown").replaceAll("_", " ")}
    </span>
  );
}

export default function Assessments() {
  const queryClient = useQueryClient();
  const toast = useToast();
  const [searchParams] = useSearchParams();
  const [studentId, setStudentId] = useState(
    searchParams.get("studentId") || ""
  );
  const [capabilities, setCapabilities] = useState({
    university: true,
    scholarship: true,
    finance: true,
    knowledge: false,
  });
  const [loanAmount, setLoanAmount] = useState("25000");
  const [loanCurrency, setLoanCurrency] = useState("EUR");
  const [loanTenure, setLoanTenure] = useState("120");
  const [knowledgeQuestion, setKnowledgeQuestion] = useState("");
  const [reviewerName, setReviewerName] = useState("Demo Counsellor");
  const [reviewComments, setReviewComments] = useState("");
  const [selectedId, setSelectedId] = useState(null);
  const [error, setError] = useState("");

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const assessmentsQuery = useQuery({
    queryKey: ["assessments", studentId],
    queryFn: () => assessmentService.list(studentId || undefined),
  });

  const runMutation = useMutation({
    mutationFn: assessmentService.run,
    onSuccess: (created) => {
      setError("");
      setSelectedId(created.id);
      toast.success(`Assessment finished (${created.status.replaceAll("_", " ")}).`);
      queryClient.invalidateQueries({ queryKey: ["assessments"] });
    },
    onError: (err) => {
      const msg = err.response?.data?.detail || "Assessment workflow failed to run.";
      setError(msg);
      toast.error(msg);
    },
  });

  const reviewMutation = useMutation({
    mutationFn: ({ id, payload }) => assessmentService.review(id, payload),
    onSuccess: (_data, vars) => {
      setReviewComments("");
      toast.success(`Assessment ${vars.payload.decision}.`);
      queryClient.invalidateQueries({ queryKey: ["assessments"] });
    },
  });

  const students = studentsQuery.data || [];
  const assessments = assessmentsQuery.data || [];
  const active =
    assessments.find((a) => a.id === selectedId) || assessments[0] || null;

  function toggleCap(key) {
    setCapabilities((prev) => ({ ...prev, [key]: !prev[key] }));
  }

  function handleRun(event) {
    event.preventDefault();
    setError("");
    const selectedCaps = Object.entries(capabilities)
      .filter(([, enabled]) => enabled)
      .map(([key]) => key);
    if (!studentId || selectedCaps.length === 0) {
      setError("Select a student and at least one workflow capability.");
      return;
    }
    runMutation.mutate({
      student_id: studentId,
      capabilities: selectedCaps,
      knowledge_question: knowledgeQuestion.trim() || null,
      loan_amount:
        capabilities.finance && loanAmount.trim() ? Number(loanAmount) : null,
      loan_currency:
        capabilities.finance && loanAmount.trim() ? loanCurrency : null,
      loan_tenure_months:
        capabilities.finance && loanTenure.trim() ? Number(loanTenure) : null,
    });
  }

  return (
    <div className="space-y-7">
      <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
        Assessments
      </h1>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <form onSubmit={handleRun} className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <div className="xl:col-span-2">
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Student
              </label>
              <select
                value={studentId}
                onChange={(e) => {
                  setStudentId(e.target.value);
                  setSelectedId(null);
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
                Loan amount / currency
              </label>
              <div className="flex gap-2">
                <input
                  type="number"
                  value={loanAmount}
                  onChange={(e) => setLoanAmount(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
                />
                <select
                  value={loanCurrency}
                  onChange={(e) => setLoanCurrency(e.target.value)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-2 py-2.5 text-sm outline-none focus:border-indigo-400"
                >
                  <option value="EUR">EUR</option>
                  <option value="USD">USD</option>
                  <option value="GBP">GBP</option>
                  <option value="CAD">CAD</option>
                  <option value="INR">INR</option>
                </select>
              </div>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-600">
                Loan tenure (months)
              </label>
              <input
                type="number"
                value={loanTenure}
                onChange={(e) => setLoanTenure(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {[
              ["university", "University matching"],
              ["scholarship", "Scholarship matching"],
              ["finance", "Loan comparison"],
              ["knowledge", "Policy RAG (optional)"],
            ].map(([key, label]) => (
              <label
                key={key}
                className={`inline-flex cursor-pointer items-center gap-2 rounded-full px-3.5 py-1.5 text-xs font-semibold ring-1 transition ${
                  capabilities[key]
                    ? "bg-indigo-50 text-indigo-700 ring-indigo-200"
                    : "bg-white text-slate-600 ring-slate-200 hover:bg-slate-50"
                }`}
              >
                <input
                  type="checkbox"
                  checked={capabilities[key]}
                  onChange={() => toggleCap(key)}
                  className="accent-indigo-600"
                />
                {label}
              </label>
            ))}
          </div>

          {capabilities.knowledge && (
            <input
              value={knowledgeQuestion}
              onChange={(e) => setKnowledgeQuestion(e.target.value)}
              placeholder="Optional policy question for the Knowledge Assistant..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
            />
          )}

          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-xs text-red-700">
              <AlertCircle size={15} />
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={!studentId || runMutation.isPending}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
          >
            <Play size={15} />
            {runMutation.isPending ? "Running workflow..." : "Run assessment"}
          </button>
        </form>
      </section>

      <div className="grid gap-6 xl:grid-cols-[320px_1fr]">
        <aside className="rounded-2xl border border-slate-200 bg-white">
          <div className="border-b border-slate-100 p-4">
            <h2 className="text-sm font-bold text-slate-900">
              Recent executions ({assessments.length})
            </h2>
          </div>

          {assessments.length === 0 ? (
            <p className="p-6 text-xs text-slate-500">
              No assessments run yet. Select a student and click Run assessment.
            </p>
          ) : (
            <div className="divide-y divide-slate-100">
              {assessments.map((a) => (
                <button
                  key={a.id}
                  onClick={() => setSelectedId(a.id)}
                  className={`w-full p-4 text-left transition hover:bg-slate-50 ${
                    active?.id === a.id ? "bg-indigo-50/60" : ""
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate font-mono text-[11px] text-slate-500">
                      {a.id.slice(0, 8)}
                    </span>
                    <Badge status={a.status} />
                  </div>
                  <p className="mt-1.5 text-xs font-medium text-slate-700">
                    {a.requested_capabilities.join(", ")}
                  </p>
                  <p className="mt-1 flex items-center gap-1 text-[11px] text-slate-400">
                    <Clock3 size={11} />
                    {new Date(a.created_at).toLocaleString()}
                  </p>
                </button>
              ))}
            </div>
          )}
        </aside>

        <section className="space-y-5">
          {!active ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
              <GitBranch className="mx-auto text-slate-300" size={38} />
              <p className="mt-3 font-semibold text-slate-700">
                No assessment selected
              </p>
            </div>
          ) : (
            <>
              <div className="rounded-2xl border border-slate-200 bg-white p-6">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-bold text-slate-900">
                      Assessment {active.id.slice(0, 8)}
                    </h2>
                    <p className="mt-0.5 text-xs text-slate-500">
                      Capabilities: {active.requested_capabilities.join(" · ")}
                    </p>
                  </div>
                  <Badge status={active.status} />
                </div>

                <div className="mt-5 grid gap-4 md:grid-cols-3">
                  {active.results?.university && (
                    <SummaryCard
                      title="Universities"
                      total={active.results.university.total}
                      good={`${active.results.university.eligible} eligible`}
                      review={`${active.results.university.needs_review} review`}
                    />
                  )}
                  {active.results?.scholarship && (
                    <SummaryCard
                      title="Scholarships"
                      total={active.results.scholarship.total}
                      good={`${active.results.scholarship.eligible} eligible`}
                      review={`${active.results.scholarship.needs_review} review`}
                    />
                  )}
                  {active.results?.finance && (
                    <SummaryCard
                      title="Loan products"
                      total={active.results.finance.total}
                      good={`${active.results.finance.potential_match} potential match`}
                      review={`${active.results.finance.needs_review} review`}
                    />
                  )}
                </div>

                {active.results?.policy_analysis && (
                  <div className="mt-5 rounded-xl border border-indigo-200 bg-indigo-50/40 p-4 text-xs text-slate-700">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="font-bold text-slate-900">
                        Lender policy analysis
                      </p>
                      <span className="rounded-full bg-white px-2 py-0.5 text-[11px] font-semibold text-indigo-700 ring-1 ring-indigo-200">
                        {active.results.policy_analysis.analysis_mode === "llm_rag"
                          ? "LLM + RAG"
                          : "Deterministic fallback"}
                      </span>
                    </div>
                    <p className="mt-1.5">{active.results.policy_analysis.summary}</p>
                    {active.results.policy_analysis.key_conditions?.length > 0 && (
                      <ul className="mt-2 list-disc space-y-0.5 pl-4">
                        {active.results.policy_analysis.key_conditions.map((c, i) => (
                          <li key={`pc-${i}`}>{c}</li>
                        ))}
                      </ul>
                    )}
                    {active.results.policy_analysis.risks_and_caveats?.length > 0 && (
                      <ul className="mt-2 list-disc space-y-0.5 pl-4 text-amber-800">
                        {active.results.policy_analysis.risks_and_caveats.map((r, i) => (
                          <li key={`pr-${i}`}>{r}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                )}

                {(active.warnings?.length > 0 || active.errors?.length > 0) && (
                  <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-800">
                    <p className="font-semibold">Warnings & partial failures</p>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4">
                      {active.warnings?.map((w, i) => (
                        <li key={`w-${i}`}>{w}</li>
                      ))}
                      {active.errors?.map((e, i) => (
                        <li key={`e-${i}`} className="text-red-700">
                          [{e.node}] {e.error}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {active.requires_human_review && !active.review_decision && (
                  <div className="mt-5 rounded-xl border border-indigo-200 bg-indigo-50/50 p-4">
                    <p className="flex items-center gap-1.5 text-sm font-bold text-slate-900">
                      <ShieldCheck size={16} className="text-indigo-600" />
                      Human review checkpoint
                    </p>
                    <div className="mt-3 grid gap-3 sm:grid-cols-2">
                      <input
                        value={reviewerName}
                        onChange={(e) => setReviewerName(e.target.value)}
                        placeholder="Reviewer name"
                        className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                      />
                      <input
                        value={reviewComments}
                        onChange={(e) => setReviewComments(e.target.value)}
                        placeholder="Optional comments..."
                        className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                      />
                    </div>
                    <div className="mt-3 flex gap-2">
                      <button
                        type="button"
                        disabled={reviewMutation.isPending || !reviewerName.trim()}
                        onClick={() =>
                          reviewMutation.mutate({
                            id: active.id,
                            payload: {
                              decision: "approved",
                              reviewer_name: reviewerName,
                              comments: reviewComments || null,
                            },
                          })
                        }
                        className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
                      >
                        <CheckCircle2 size={14} /> Approve assessment
                      </button>
                      <button
                        type="button"
                        disabled={reviewMutation.isPending || !reviewerName.trim()}
                        onClick={() =>
                          reviewMutation.mutate({
                            id: active.id,
                            payload: {
                              decision: "rejected",
                              reviewer_name: reviewerName,
                              comments: reviewComments || null,
                            },
                          })
                        }
                        className="inline-flex items-center gap-1.5 rounded-lg border border-red-200 bg-white px-3.5 py-2 text-xs font-semibold text-red-600 hover:bg-red-50"
                      >
                        <XCircle size={14} /> Reject
                      </button>
                    </div>
                  </div>
                )}

                {active.review_decision && (
                  <p className="mt-4 text-xs text-slate-600">
                    Reviewed by <strong>{active.reviewer_name}</strong> · Decision:{" "}
                    <strong className="capitalize">{active.review_decision}</strong>
                    {active.review_comments ? ` — "${active.review_comments}"` : ""}
                  </p>
                )}
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6">
                <h3 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                  <GitBranch size={16} className="text-indigo-600" />
                  LangGraph execution trace
                </h3>
                <div className="mt-4 overflow-x-auto pb-2">
                  <Stepper
                    steps={(active.events || []).map((ev) => ({
                      label: ev.node_name.replaceAll("_", " "),
                      hint:
                        ev.duration_ms != null ? `${ev.duration_ms} ms` : ev.status,
                      status:
                        ev.status === "completed"
                          ? "completed"
                          : ev.status === "awaiting_review"
                          ? "warning"
                          : ev.status === "failed"
                          ? "failed"
                          : "upcoming",
                    }))}
                  />
                </div>
                <div className="mt-4 space-y-2.5">
                  {(active.events || []).map((ev) => (
                    <div
                      key={ev.id}
                      className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50 px-4 py-2.5 text-xs"
                    >
                      <div className="min-w-0">
                        <span className="font-mono font-semibold text-slate-800">
                          {ev.node_name}
                        </span>
                        <span className="ml-2 text-slate-600">{ev.message}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[11px] text-slate-400">
                          {ev.duration_ms != null ? `${ev.duration_ms} ms` : ""}
                        </span>
                        <Badge status={ev.status} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}

function SummaryCard({ title, total, good, review }) {
  return (
    <div className="rounded-xl border border-slate-100 bg-slate-50 p-4">
      <p className="text-xs font-medium text-slate-500">{title}</p>
      <p className="mt-1 text-2xl font-bold text-slate-900">{total}</p>
      <p className="mt-1 text-[11px] text-slate-600">
        {good} · {review}
      </p>
    </div>
  );
}
