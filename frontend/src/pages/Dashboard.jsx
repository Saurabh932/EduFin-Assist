import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  Users,
  Building2,
  Award,
  Landmark,
  GitBranch,
  AlertCircle,
  ArrowUpRight,
  Plus,
  Sparkles,
  BookOpen,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { universityService } from "../services/universityService";
import { scholarshipService } from "../services/scholarshipService";
import { financeService } from "../services/financeService";
import { assessmentService } from "../services/assessmentService";
import knowledgeService from "../services/knowledgeService";
import StatCard from "../components/ui/StatCard";

const ASSESSMENT_BADGE = {
  completed: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  approved: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  awaiting_review: "bg-amber-50 text-amber-800 ring-amber-200",
  rejected: "bg-red-50 text-red-700 ring-red-200",
  failed: "bg-red-50 text-red-700 ring-red-200",
};

export default function Dashboard() {
  const navigate = useNavigate();

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const universitiesQuery = useQuery({
    queryKey: ["universities", "", ""],
    queryFn: () => universityService.getUniversities({ limit: 100, offset: 0 }),
  });

  const scholarshipsQuery = useQuery({
    queryKey: ["scholarships", "", ""],
    queryFn: () => scholarshipService.getScholarships({ limit: 100, offset: 0 }),
  });

  const loansQuery = useQuery({
    queryKey: ["loan-products", "", "", ""],
    queryFn: () => financeService.getLoanProducts({ limit: 100, offset: 0 }),
  });

  const assessmentsQuery = useQuery({
    queryKey: ["assessments", ""],
    queryFn: () => assessmentService.list(),
  });

  const knowledgeQuery = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
  });

  const students = studentsQuery.data || [];
  const universities = universitiesQuery.data || [];
  const scholarships = scholarshipsQuery.data || [];
  const loanProducts = loansQuery.data || [];
  const assessments = assessmentsQuery.data || [];
  const knowledgeCount = knowledgeQuery.data?.items?.length ?? 0;
  const awaitingReviewCount = assessments.filter(
    (a) => a.status === "awaiting_review"
  ).length;

  const studentNameById = Object.fromEntries(
    students.map((s) => [s.id, `${s.first_name} ${s.last_name}`])
  );

  const recentStudents = [...students]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 6);

  const recentAssessments = assessments.slice(0, 5);

  return (
    <div className="space-y-8">
      <section className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
            Counsellor Dashboard
          </p>
          <h1 className="mt-1.5 text-3xl font-bold tracking-tight text-slate-900">
            Good to see you
          </h1>
          <p className="mt-1.5 text-sm text-slate-500">
            Unified view of students, eligibility matching, loan comparisons,
            RAG knowledge, and LangGraph assessments.
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            onClick={() => navigate("/assessments")}
            className="flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-sm font-semibold text-indigo-700 transition hover:bg-indigo-100"
          >
            <GitBranch size={16} />
            Run assessment
          </button>
          <button
            onClick={() => navigate("/students")}
            className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Plus size={18} />
            Add student
          </button>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Total students"
          value={studentsQuery.isLoading ? "—" : students.length}
          description="Registered student profiles"
          icon={Users}
        />
        <StatCard
          title="Universities"
          value={universitiesQuery.isLoading ? "—" : universities.length}
          description="Active catalogue institutions"
          icon={Building2}
        />
        <StatCard
          title="Scholarships"
          value={scholarshipsQuery.isLoading ? "—" : scholarships.length}
          description="Structured funding opportunities"
          icon={Award}
        />
        <StatCard
          title="Loan products"
          value={loansQuery.isLoading ? "—" : loanProducts.length}
          description="Source-backed lender products"
          icon={Landmark}
        />
      </section>

      <section className="grid gap-4 sm:grid-cols-3">
        <StatCard
          title="Assessments run"
          value={assessmentsQuery.isLoading ? "—" : assessments.length}
          description="LangGraph workflow executions"
          icon={GitBranch}
        />
        <StatCard
          title="Awaiting review"
          value={assessmentsQuery.isLoading ? "—" : awaitingReviewCount}
          description="Human checkpoints pending"
          icon={AlertCircle}
        />
        <StatCard
          title="Knowledge docs"
          value={knowledgeQuery.isLoading ? "—" : knowledgeCount}
          description="Indexed policy & reference files"
          icon={BookOpen}
        />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.25fr_1fr]">
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 p-5">
            <div>
              <h2 className="font-bold text-slate-900">Recent students</h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Open a profile to upload documents or verify records
              </p>
            </div>

            <button
              onClick={() => navigate("/students")}
              className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-800"
            >
              View all <ArrowUpRight size={16} />
            </button>
          </div>

          {studentsQuery.isLoading ? (
            <p className="p-6 text-sm text-slate-500">Loading students...</p>
          ) : studentsQuery.isError ? (
            <p className="p-6 text-sm text-red-600">
              Could not load students. Check that the backend is running.
            </p>
          ) : recentStudents.length === 0 ? (
            <div className="p-12 text-center">
              <Users className="mx-auto text-slate-300" size={34} />
              <h3 className="mt-4 font-semibold text-slate-800">
                No students yet
              </h3>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {recentStudents.map((student) => (
                <button
                  key={student.id}
                  onClick={() => navigate(`/students/${student.id}`)}
                  className="flex w-full items-center justify-between gap-4 px-5 py-3.5 text-left transition hover:bg-slate-50"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-indigo-50 text-xs font-bold text-indigo-700">
                      {student.first_name?.[0]}
                      {student.last_name?.[0]}
                    </div>

                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-800">
                        {student.first_name} {student.last_name}
                      </p>
                      <p className="truncate text-xs text-slate-500">
                        {student.email || "No email provided"}
                        {student.target_country
                          ? ` · ${student.target_country}`
                          : ""}
                      </p>
                    </div>
                  </div>

                  <ArrowUpRight size={16} className="shrink-0 text-slate-400" />
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="flex flex-col gap-6">
          <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-100 p-5">
              <div>
                <h2 className="font-bold text-slate-900">Recent assessments</h2>
                <p className="mt-0.5 text-xs text-slate-500">
                  Latest LangGraph workflow runs
                </p>
              </div>
              <button
                onClick={() => navigate("/assessments")}
                className="flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-800"
              >
                Open <ArrowUpRight size={16} />
              </button>
            </div>

            {recentAssessments.length === 0 ? (
              <p className="p-6 text-xs text-slate-500">
                No assessments run yet. Click <strong>Run assessment</strong> to
                coordinate university, scholarship, and loan checks in one flow.
              </p>
            ) : (
              <div className="divide-y divide-slate-100">
                {recentAssessments.map((a) => (
                  <button
                    key={a.id}
                    onClick={() =>
                      navigate(`/assessments?studentId=${a.student_id}`)
                    }
                    className="flex w-full items-center justify-between gap-3 px-5 py-3 text-left hover:bg-slate-50"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-800">
                        {studentNameById[a.student_id] ||
                          `Student ${a.student_id.slice(0, 8)}`}
                      </p>
                      <p className="truncate text-[11px] text-slate-500">
                        {a.requested_capabilities.join(" · ")}
                      </p>
                    </div>
                    <span
                      className={`shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-semibold capitalize ring-1 ${
                        ASSESSMENT_BADGE[a.status] ||
                        "bg-slate-100 text-slate-600 ring-slate-200"
                      }`}
                    >
                      {a.status.replaceAll("_", " ")}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="rounded-2xl bg-gradient-to-br from-indigo-700 to-violet-800 p-6 text-white shadow-sm">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/15">
              <Sparkles size={20} />
            </div>

            <h2 className="mt-4 text-lg font-bold">Quick actions</h2>
            <p className="mt-1.5 text-xs leading-5 text-indigo-100">
              Jump directly into deterministic matching or policy research.
            </p>

            <div className="mt-4 flex flex-wrap gap-2">
              <button
                onClick={() => navigate("/matching")}
                className="rounded-lg bg-white px-3 py-2 text-xs font-bold text-indigo-700 hover:bg-indigo-50"
              >
                Programmes
              </button>
              <button
                onClick={() => navigate("/scholarship-matching")}
                className="rounded-lg bg-white/15 px-3 py-2 text-xs font-semibold text-white hover:bg-white/25"
              >
                Scholarships
              </button>
              <button
                onClick={() => navigate("/loan-comparison")}
                className="rounded-lg bg-white/15 px-3 py-2 text-xs font-semibold text-white hover:bg-white/25"
              >
                Loans
              </button>
              <button
                onClick={() => navigate("/knowledge/assistant")}
                className="rounded-lg bg-white/15 px-3 py-2 text-xs font-semibold text-white hover:bg-white/25"
              >
                Ask AI
              </button>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}