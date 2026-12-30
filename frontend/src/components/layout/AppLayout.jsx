import { useEffect, useState } from "react";
import { Link, Outlet, useLocation } from "react-router-dom";
import { Bell, Moon, Search, Sparkles, Sun } from "lucide-react";
import Sidebar from "./Sidebar";

export default function AppLayout() {
  const { pathname } = useLocation();
  const [darkMode, setDarkMode] = useState(() => {
    const saved = localStorage.getItem("edufin-theme");
    return saved ? saved === "dark" : true;
  });

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) {
      root.classList.add("dark");
      localStorage.setItem("edufin-theme", "dark");
    } else {
      root.classList.remove("dark");
      localStorage.setItem("edufin-theme", "light");
    }
  }, [darkMode]);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white/90 px-6 backdrop-blur-md md:px-8">
          <div className="relative w-full max-w-md">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              type="search"
              placeholder="Search students, documents..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2 pl-9 pr-4 text-sm outline-none transition focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          <div className="ml-4 flex items-center gap-3">
            <button
              type="button"
              onClick={() => setDarkMode((prev) => !prev)}
              title={darkMode ? "Switch to light mode" : "Switch to dark mode"}
              aria-label="Toggle color theme"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-indigo-600"
            >
              {darkMode ? <Sun size={18} /> : <Moon size={18} />}
            </button>

            <button
              title="Notifications"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-indigo-600"
            >
              <Bell size={18} />
            </button>

            <Link
              to="/knowledge/assistant"
              className="hidden items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 ring-1 ring-indigo-100 transition hover:bg-indigo-100 sm:flex"
            >
              <Sparkles size={14} />
              AI Workspace
            </Link>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1440px] flex-1 p-6 md:p-8">
          <div key={pathname} className="swap-blur">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
