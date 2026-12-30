import { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Award,
  Building2,
  ChevronLeft,
  ChevronRight,
  Database,
  GitBranch,
  GraduationCap,
  Home,
  Landmark,
  MessageSquareText,
  Scale,
  Target,
  Users,
} from "lucide-react";

import BrandLogo from "../ui/BrandLogo";

const navigation = [
  { name: "Overview", fullName: "Overview", path: "/", icon: Home, end: true },
  { name: "Students", fullName: "Students", path: "/students", icon: Users },
  {
    name: "Universities",
    fullName: "Universities",
    path: "/universities",
    icon: Building2,
  },
  {
    name: "Matching",
    fullName: "Programme Matching",
    path: "/matching",
    icon: Target,
    end: true,
  },
  {
    name: "Scholarships",
    fullName: "Scholarships",
    path: "/scholarships",
    icon: Award,
  },
  {
    name: "Awards",
    fullName: "Scholarship Matching",
    path: "/scholarship-matching",
    icon: GraduationCap,
    end: true,
  },
  { name: "Loans", fullName: "Loan Products", path: "/loans", icon: Landmark, end: true },
  {
    name: "Compare",
    fullName: "Loan Comparison",
    path: "/loan-comparison",
    icon: Scale,
    end: true,
  },
  {
    name: "Assess",
    fullName: "Assessments",
    path: "/assessments",
    icon: GitBranch,
    end: true,
  },
  {
    name: "Knowledge",
    fullName: "Knowledge Base",
    path: "/knowledge",
    icon: Database,
    end: true,
  },
  {
    name: "Assistant",
    fullName: "Knowledge Assistant",
    path: "/knowledge/assistant",
    icon: MessageSquareText,
  },
];

export default function Sidebar() {
  const [expanded, setExpanded] = useState(false);

  return (
    <aside
      className={`sticky top-0 flex h-screen shrink-0 flex-col overflow-y-auto bg-white py-4 transition-[width] duration-200 ${
        expanded ? "w-56 px-3" : "w-[88px] items-center px-2"
      }`}
    >
      {/* Brand mark */}
      <div
        className={`mb-5 flex shrink-0 items-center ${
          expanded ? "px-1.5" : "justify-center"
        }`}
      >
        <BrandLogo showWordmark={expanded} size={38} />
      </div>

      {/* Collapsed = icon over short label (matching screenshot); Expanded = icon + full name */}
      <nav
        className={`flex w-full flex-1 flex-col gap-1 ${
          expanded ? "" : "items-center"
        }`}
      >
        {navigation.map(({ name, fullName, path, icon: Icon, end }) => (
          <NavLink
            key={path}
            to={path}
            end={end}
            title={fullName}
            className={({ isActive }) =>
              `flex w-full items-center transition-colors ${
                expanded
                  ? "flex-row gap-3 rounded-xl px-3 py-2.5 text-sm font-medium"
                  : "flex-col justify-center gap-1 rounded-xl px-1.5 py-2.5"
              } ${
                isActive
                  ? "bg-slate-100 text-slate-900"
                  : "text-slate-500 hover:bg-slate-50 hover:text-slate-900"
              }`
            }
          >
            <Icon size={expanded ? 18 : 19} className="shrink-0" />
            <span
              className={
                expanded
                  ? "truncate"
                  : "max-w-full truncate text-[10px] font-medium leading-tight"
              }
            >
              {expanded ? fullName : name}
            </span>
          </NavLink>
        ))}
      </nav>

      {/* Expand / Collapse toggle */}
      <button
        type="button"
        onClick={() => setExpanded((prev) => !prev)}
        aria-label={expanded ? "Collapse sidebar" : "Expand sidebar"}
        title={expanded ? "Collapse sidebar" : "Expand sidebar"}
        className={`mt-3 flex h-8 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-slate-500 hover:bg-slate-200 hover:text-slate-900 ${
          expanded ? "w-full gap-2 text-xs font-medium" : "w-8 self-center"
        }`}
      >
        {expanded ? (
          <>
            <ChevronLeft size={15} />
            <span>Collapse</span>
          </>
        ) : (
          <ChevronRight size={15} />
        )}
      </button>
    </aside>
  );
}
