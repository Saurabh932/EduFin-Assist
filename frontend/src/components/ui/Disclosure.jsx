import { useState } from "react";
import { ChevronDown } from "lucide-react";

export default function Disclosure({
  label,
  defaultOpen = false,
  badge,
  children,
  className = "",
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className={`rounded-xl border border-slate-200 bg-slate-50/70 ${className}`}>
      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-3 px-4 py-2.5 text-left text-xs font-semibold text-slate-700 transition hover:text-slate-950"
      >
        <span className="flex items-center gap-2">
          {label}
          {badge}
        </span>
        <ChevronDown
          size={15}
          className={`shrink-0 text-slate-400 transition-transform ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>

      {open && (
        <div className="border-t border-slate-200/80 px-4 py-3.5">{children}</div>
      )}
    </div>
  );
}
