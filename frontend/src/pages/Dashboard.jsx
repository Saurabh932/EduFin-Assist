import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  Users,
  FileText,
  ArrowUpRight,
  Plus,
  Sparkles,
  Clock3,
} from "lucide-react";

import { studentService } from "../services/studentService";
import StatCard from "../components/ui/StatCard";

export default function Dashboard() {
  const navigate = useNavigate();

  const {
    data: students = [],
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const recentStudents = [...students]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 5);

  return (
    <div className="space-y-8">
      <section className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-indigo-600">
            Workspace overview
          </p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">
            Good to see you
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Manage student profiles and intelligent document processing.
          </p>
        </div>

        <button
          onClick={() => navigate("/students")}
          className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          <Plus size={18} />
          Add student
        </button>
      </section>

      <section className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total students"
          value={isLoading ? "—" : students.length}
          description="Registered student profiles"
          icon={Users}
        />

        <StatCard
          title="Document processing"
          value="—"
          description="Global document statistics coming next"
          icon={FileText}
        />

        <StatCard
          title="Pending reviews"
          value="—"
          description="Review queue coming next"
          icon={Clock3}
        />

        <StatCard
          title="AI insights"
          value="—"
          description="Insights will appear as AI workflows run"
          icon={Sparkles}
        />
      </section>

      <section className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">
        <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 p-6">
            <div>
              <h2 className="font-bold text-slate-900">Recent students</h2>
              <p className="mt-1 text-xs text-slate-500">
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

          {isLoading ? (
            <p className="p-6 text-sm text-slate-500">Loading students...</p>
          ) : isError ? (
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
                  className="flex w-full items-center justify-between gap-4 px-6 py-4 text-left transition hover:bg-slate-50"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-indigo-50 text-sm font-bold text-indigo-700">
                      {student.first_name?.[0]}
                      {student.last_name?.[0]}
                    </div>

                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-800">
                        {student.first_name} {student.last_name}
                      </p>
                      <p className="truncate text-xs text-slate-500">
                        {student.email || "No email provided"}
                      </p>
                    </div>
                  </div>

                  <ArrowUpRight size={17} className="shrink-0 text-slate-400" />
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="rounded-2xl bg-gradient-to-br from-indigo-700 to-violet-800 p-7 text-white shadow-sm">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15">
            <Sparkles size={22} />
          </div>

          <h2 className="mt-6 text-xl font-bold">
            Intelligent document processing
          </h2>

          <p className="mt-3 text-sm leading-6 text-indigo-100">
            Upload student documents, extract structured information and
            review AI-generated insights in one workflow.
          </p>

          <button
            onClick={() => navigate("/students")}
            className="mt-7 flex items-center gap-2 rounded-xl bg-white px-4 py-3 text-sm font-bold text-indigo-700 transition hover:bg-indigo-50"
          >
            Manage students
            <ArrowUpRight size={17} />
          </button>
        </div>
      </section>
    </div>
  );
}