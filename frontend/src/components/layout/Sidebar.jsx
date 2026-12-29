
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
} from "lucide-react";

const navigation = [
  {
    name: "Overview",
    path: "/",
    icon: LayoutDashboard,
    end: true,
  },
  {
    name: "Students",
    path: "/students",
    icon: Users,
  },
  {
    name: "Universities",
    path: "/universities",
    icon: Building2,
  },
  {
    name: "Student Matching",
    path: "/matching",
    icon: Target,
  },
  {
    name: "Knowledge Base",
    path: "/knowledge",
    icon: Database,
    end: true,
  },
  {
    name: "Knowledge Assistant",
    path: "/knowledge/assistant",
    icon: MessageSquareText,
  },
];

export default function Sidebar() {
  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col border-r border-slate-200 bg-white">
      <div className="flex h-20 items-center gap-3 border-b border-slate-100 px-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white">
          <GraduationCap size={23} />
        </div>

        <div>
          <h1 className="text-lg font-bold tracking-tight text-slate-900">
            EduFin Assist
          </h1>
          <p className="text-xs text-slate-500">
            Intelligence platform
          </p>
        </div>
      </div>

      <div className="px-4 pt-7">
        <p className="mb-3 px-3 text-[10px] font-bold uppercase tracking-[0.15em] text-slate-400">
          Workspace
        </p>

        <nav className="space-y-1">
          {navigation.map(({ name, path, icon: Icon, end }) => (
            <NavLink
              key={path}
              to={path}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                  isActive
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                }`
              }
            >
              <Icon size={19} />
              {name}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="mt-auto border-t border-slate-100 p-4">
        <div className="flex items-center gap-3 rounded-xl bg-slate-50 p-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-100 text-sm font-bold text-indigo-700">
            CA
          </div>

          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-slate-800">
              Counsellor Account
            </p>
            <p className="text-xs text-slate-500">Workspace</p>
          </div>

          <Settings className="ml-auto text-slate-400" size={17} />
        </div>
      </div>
    </aside>
  );
}
