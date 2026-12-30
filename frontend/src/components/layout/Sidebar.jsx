import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  GraduationCap,
  Settings,
  Database,
  MessageSquareText,
  Building2,
  Target,
  Award,
  Landmark,
  Scale,
  GitBranch,
} from "lucide-react";

const sections = [
  {
    label: "Workspace",
    items: [
      { name: "Overview", path: "/", icon: LayoutDashboard, end: true },
      { name: "Students", path: "/students", icon: Users },
    ],
  },
  {
    label: "Intelligence",
    items: [
      { name: "Universities", path: "/universities", icon: Building2 },
      { name: "Programme Matching", path: "/matching", icon: Target, end: true },
      { name: "Scholarships", path: "/scholarships", icon: Award },
      {
        name: "Scholarship Matching",
        path: "/scholarship-matching",
        icon: GraduationCap,
        end: true,
      },
      { name: "Loan Products", path: "/loans", icon: Landmark, end: true },
      { name: "Loan Comparison", path: "/loan-comparison", icon: Scale, end: true },
      { name: "Assessments", path: "/assessments", icon: GitBranch, end: true },
    ],
  },
  {
    label: "Knowledge",
    items: [
      { name: "Knowledge Base", path: "/knowledge", icon: Database, end: true },
      {
        name: "Knowledge Assistant",
        path: "/knowledge/assistant",
        icon: MessageSquareText,
      },
    ],
  },
];

export default function Sidebar() {
  return (
    <aside className="sticky top-0 flex h-screen w-64 shrink-0 flex-col overflow-y-auto border-r border-slate-200 bg-white">
      <div className="flex h-16 shrink-0 items-center gap-3 border-b border-slate-100 px-5">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white shadow-sm">
          <GraduationCap size={20} />
        </div>

        <div className="min-w-0">
          <h1 className="truncate text-base font-bold tracking-tight text-slate-900">
            EduFin Assist
          </h1>
          <p className="truncate text-[11px] text-slate-500">
            Intelligence platform
          </p>
        </div>
      </div>

      <div className="flex-1 space-y-6 px-3 py-5">
        {sections.map((section) => (
          <div key={section.label}>
            <p className="mb-2 px-3 text-[10px] font-bold uppercase tracking-[0.14em] text-slate-400">
              {section.label}
            </p>

            <nav className="space-y-0.5">
              {section.items.map(({ name, path, icon: Icon, end }) => (
                <NavLink
                  key={path}
                  to={path}
                  end={end}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                      isActive
                        ? "bg-indigo-50 text-indigo-700"
                        : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                    }`
                  }
                >
                  <Icon size={18} className="shrink-0" />
                  <span className="truncate">{name}</span>
                </NavLink>
              ))}
            </nav>
          </div>
        ))}
      </div>

      <div className="mt-auto shrink-0 border-t border-slate-100 p-3">
        <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-2.5">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-indigo-100 text-xs font-bold text-indigo-700">
            CA
          </div>

          <div className="min-w-0 flex-1">
            <p className="truncate text-xs font-semibold text-slate-800">
              Counsellor Account
            </p>
            <p className="truncate text-[11px] text-slate-500">Workspace</p>
          </div>

          <Settings className="shrink-0 text-slate-400" size={16} />
        </div>
      </div>
    </aside>
  );
}