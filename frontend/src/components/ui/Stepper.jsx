import { Check, AlertCircle } from "lucide-react";

export default function Stepper({ steps }) {
  return (
    <div className="flex w-full flex-wrap items-center gap-y-3">
      {steps.map((step, index) => {
        const isLast = index === steps.length - 1;
        const status = step.status || "upcoming"; // completed | active | warning | failed | upcoming

        const circleClass =
          status === "completed"
            ? "bg-emerald-600 text-white"
            : status === "active"
            ? "bg-slate-900 text-white ring-4 ring-slate-200"
            : status === "warning"
            ? "bg-amber-500 text-white"
            : status === "failed"
            ? "bg-red-600 text-white"
            : "border border-slate-300 bg-white text-slate-500";

        const labelClass =
          status === "upcoming"
            ? "text-slate-400"
            : status === "failed"
            ? "text-red-700"
            : "text-slate-800";

        return (
          <div
            key={step.label}
            className={`flex items-center ${isLast ? "" : "flex-1 min-w-[120px]"}`}
          >
            <div className="flex items-center gap-2.5">
              <div
                className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-bold ${circleClass}`}
              >
                {status === "completed" ? (
                  <Check size={14} />
                ) : status === "warning" || status === "failed" ? (
                  <AlertCircle size={14} />
                ) : (
                  index + 1
                )}
              </div>
              <div className="min-w-0">
                <p className={`whitespace-nowrap text-xs font-semibold ${labelClass}`}>
                  {step.label}
                </p>
                {step.hint && (
                  <p className="whitespace-nowrap text-[10px] text-slate-500">
                    {step.hint}
                  </p>
                )}
              </div>
            </div>

            {!isLast && (
              <div
                className={`mx-3 h-px flex-1 ${
                  status === "completed" ? "bg-emerald-400" : "bg-slate-200"
                }`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}
