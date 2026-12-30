import { useEffect, useRef, useState } from "react";
import { ChevronDown } from "lucide-react";

export default function ActionMenu({ label = "Actions", items = [] }) {
  const [open, setOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const containerRef = useRef(null);

  useEffect(() => {
    if (open || !mounted) return;
    const timer = window.setTimeout(() => setMounted(false), 130);
    return () => window.clearTimeout(timer);
  }, [open, mounted]);

  useEffect(() => {
    function handleOutside(event) {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setOpen(false);
      }
    }
    function handleEscape(event) {
      if (event.key === "Escape") setOpen(false);
    }
    if (open) {
      document.addEventListener("mousedown", handleOutside);
      document.addEventListener("keydown", handleEscape);
    }
    return () => {
      document.removeEventListener("mousedown", handleOutside);
      document.removeEventListener("keydown", handleEscape);
    };
  }, [open]);

  return (
    <div ref={containerRef} className="relative inline-block">
      <button
        type="button"
        onClick={() => {
          if (!open) setMounted(true);
          setOpen((prev) => !prev);
        }}
        aria-haspopup="menu"
        aria-expanded={open}
        className="inline-flex items-center gap-1.5 rounded-xl bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
      >
        {label}
        <ChevronDown
          size={14}
          className={`text-slate-400 transition-transform duration-150 ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>

      {mounted && (
        <div
          role="menu"
          className={`absolute right-0 z-40 mt-2 min-w-[200px] rounded-xl bg-white p-1.5 shadow-lg ${
            open ? "motion-menu-enter" : "motion-menu-exit pointer-events-none"
          }`}
        >
          {items.map((item) => (
            <button
              key={item.label}
              type="button"
              role="menuitem"
              onClick={() => {
                setOpen(false);
                item.onSelect?.();
              }}
              className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm text-slate-700 hover:bg-slate-100 hover:text-slate-900"
            >
              <span>{item.label}</span>
              {item.hint && (
                <span className="text-[11px] text-slate-400">{item.hint}</span>
              )}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
