import { Outlet } from "react-router-dom";
import { Bell, Search, Sparkles } from "lucide-react";
import Sidebar from "./Sidebar";

export default function AppLayout() {
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar />

      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-8 backdrop-blur">
          <div className="relative w-full max-w-md">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              type="search"
              placeholder="Search students, documents..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-4 text-sm outline-none transition focus:border-indigo-400 focus:bg-white"
            />
          </div>

          <div className="ml-6 flex items-center gap-5">
            <button
              title="Notifications"
              className="text-slate-500 transition hover:text-indigo-600"
            >
              <Bell size={20} />
            </button>

            <div className="hidden items-center gap-2 rounded-full bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 sm:flex">
              <Sparkles size={15} />
              AI Workspace
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-[1600px] p-6 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}