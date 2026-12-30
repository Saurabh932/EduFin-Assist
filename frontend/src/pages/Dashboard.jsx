import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  Users,
  Building2,
  Award,
  ArrowUpRight,
  Plus,
  Sparkles,
  BookOpen,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { universityService } from "../services/universityService";
import { scholarshipService } from "../services/scholarshipService";
import knowledgeService from "../services/knowledgeService";
import StatCard from "../components/ui/StatCard";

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

  const knowledgeQuery = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
  });

  const students = studentsQuery.data || [];
  const universities = universitiesQuery.data || [];
  const scholarships = scholarshipsQuery.data || [];
  const knowledgeCount = knowledgeQuery.data?.items?.length ?? 0;

  const recentStudents = [...students]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 6);

  return (
    <div className="space-y-8">
      <section className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
            Workspace overview
          </p>
          <h1 className="mt-1.5 text-3xl font-bold tracking-tight text-slate-900">
            Good to see you
          </h1>
          <p className="mt-1.5 text-sm text-slate-500">
            Manage student profiles, eligibility matching, and knowledge retrieval.
          </p>
        </div>

        <button
          onClick={() => navigate("/students")}
          className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          <Plus size={18} />
          Add student
        </button>
      </section>

      <section className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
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
          title="Knowledge docs"
          value={knowledgeQuery.isLoading ? "—" : knowledgeCount}
          description="Indexed policy & reference files"
          icon={BookOpen}
        />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 p-5">
            <div>
              <h2 className="font-bold text-slate-900">Recent students</h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Recently created student profiles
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
              <p className="mt-2 text-sm text-slate-500">
                Create your first student profile to get started.
              </p>
              <button
                onClick={() => navigate("/students")}
                className="mt-5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
              >
                Add student
              </button>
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
                        {student.target_country ? ` · ${student.target_country}` : ""}
                      </p>
                    </div>
                  </div>

                  <ArrowUpRight size={16} className="shrink-0 text-slate-400" />
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="flex flex-col justify-between rounded-2xl bg-gradient-to-br from-indigo-700 to-violet-800 p-7 text-white shadow-sm">
          <div>
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15">
              <Sparkles size={22} />
            </div>

            <h2 className="mt-5 text-xl font-bold">
              Counsellor intelligence workflow
            </h2>

            <p className="mt-2.5 text-sm leading-6 text-indigo-100">
              Extract structured data from student documents, run deterministic
              university & scholarship matching, and ask grounded policy questions.
            </p>
          </div>

          <div className="mt-6 flex flex-wrap gap-2.5">
            <button
              onClick={() => navigate("/matching")}
              className="flex items-center gap-1.5 rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-indigo-700 transition hover:bg-indigo-50"
            >
              Match programmes
              <ArrowUpRight size={15} />
            </button>
            <button
              onClick={() => navigate("/scholarship-matching")}
              className="flex items-center gap-1.5 rounded-xl bg-white/15 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-white/25"
            >
              Match scholarships
              <ArrowUpRight size={15} />
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}