import { useEffect, useState } from "react";

export default function CountUp({ value, duration = 450 }) {
  const numericTarget = typeof value === "number" && Number.isFinite(value) ? value : null;
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (numericTarget === null) return;
    const prefersReduced =
      typeof window !== "undefined" &&
      window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced || numericTarget === 0) {
      const id = requestAnimationFrame(() => setDisplay(numericTarget));
      return () => cancelAnimationFrame(id);
    }

    let rafId = null;
    const start = performance.now();

    function step(now) {
      const elapsed = now - start;
      const t = Math.min(1, elapsed / duration);
      // Fast start, smooth settle (easeOutExpo)
      const eased = t === 1 ? 1 : 1 - Math.pow(2, -10 * t);
      setDisplay(Math.round(numericTarget * eased));
      if (t < 1) {
        rafId = requestAnimationFrame(step);
      }
    }

    rafId = requestAnimationFrame(step);
    return () => {
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, [numericTarget, duration]);

  if (numericTarget === null) return value;
  return display.toLocaleString();
}
