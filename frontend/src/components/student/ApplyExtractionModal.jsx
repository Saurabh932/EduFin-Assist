import { useState } from "react";
import { createPortal } from "react-dom";
import {
  CheckCircle2,
  GraduationCap,
  Landmark,
  Languages,
  Loader2,
  Sparkles,
  UserCheck,
  X,
} from "lucide-react";

function detectScoreFormat(testType, testDate) {
  if (testType === "ielts") return "ielts_band";
  if (testType === "pte") return "pte_gse";
  if (testType === "toefl") {
    return testDate && testDate >= "2026-01-21"
      ? "toefl_2026"
      : "toefl_legacy_120";
  }
  return "ielts_band";
}

function buildInitialState(extractedData) {
  const d = extractedData || {};

  const hasEligibility = Boolean(
    d.nationality ||
      d.country_of_residence ||
      typeof d.financial_need_declared === "boolean"
  );
  const hasAcademic = Boolean(
    d.institution_name ||
      d.qualification ||
      d.program ||
      (d.cgpa !== undefined && d.cgpa !== null) ||
      (d.overall_percentage !== undefined && d.overall_percentage !== null)
  );
  const rawTestType = String(d.language_test_type || "").toLowerCase();
  const validTestType = ["ielts", "toefl", "pte"].includes(rawTestType)
    ? rawTestType
    : "";
  const hasLanguage = Boolean(
    validTestType ||
      (d.language_overall_score !== undefined &&
        d.language_overall_score !== null)
  );
  const hasFinancial = Boolean(
    d.co_applicant_name || d.annual_income || d.financial_year || d.bank_name
  );

  const isCgpa = d.cgpa !== undefined && d.cgpa !== null;
  const gradingSystem = isCgpa
    ? d.cgpa <= 4
      ? "GPA"
      : "CGPA"
    : "Percentage";
  const maxScore = isCgpa ? (d.cgpa <= 4 ? "4.0" : "10.0") : "100";
  const score = isCgpa
    ? String(d.cgpa)
    : d.overall_percentage !== undefined && d.overall_percentage !== null
      ? String(d.overall_percentage)
      : "";

  const testDate =
    d.language_test_date || new Date().toISOString().slice(0, 10);

  return {
    hasEligibility,
    hasAcademic,
    hasLanguage,
    hasFinancial,
    applyEligibility: hasEligibility,
    applyAcademic: hasAcademic,
    applyLanguage: hasLanguage,
    eligibility: {
      nationality: d.nationality || "",
      country_of_residence: d.country_of_residence || "",
      financial_need_declared: Boolean(d.financial_need_declared),
    },
    academic: {
      qualification: d.qualification || "",
      institution_name: d.institution_name || "",
      field_of_study: d.program || "",
      grading_system: gradingSystem,
      score,
      maximum_score: maxScore,
      graduation_year: d.graduation_year ? String(d.graduation_year) : "",
    },
    language: {
      test_type: validTestType || "ielts",
      test_date: testDate,
      overall_score:
        d.language_overall_score !== undefined &&
        d.language_overall_score !== null
          ? String(d.language_overall_score)
          : "",
      listening_score:
        d.language_listening_score !== undefined &&
        d.language_listening_score !== null
          ? String(d.language_listening_score)
          : "",
      reading_score:
        d.language_reading_score !== undefined &&
        d.language_reading_score !== null
          ? String(d.language_reading_score)
          : "",
      writing_score:
        d.language_writing_score !== undefined &&
        d.language_writing_score !== null
          ? String(d.language_writing_score)
          : "",
      speaking_score:
        d.language_speaking_score !== undefined &&
        d.language_speaking_score !== null
          ? String(d.language_speaking_score)
          : "",
    },
    financial: {
      co_applicant_name: d.co_applicant_name || "",
      annual_income: d.annual_income || "",
      financial_year: d.financial_year || "",
      bank_name: d.bank_name || "",
    },
  };
}

function Field({ label, children, className = "" }) {
  return (
    <div className={className}>
      <label className="mb-1 block text-[11px] font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </label>
      {children}
    </div>
  );
}

const inputCls =
  "w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 outline-none transition focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100";

export default function ApplyExtractionModal({
  extraction,
  isSubmitting,
  errorMessage,
  onClose,
  onApply,
}) {
  const [form, setForm] = useState(() =>
    buildInitialState(extraction?.extracted_data)
  );

  if (!extraction) return null;

  const nothingSelected =
    !form.applyEligibility && !form.applyAcademic && !form.applyLanguage;
  const nothingDetected =
    !form.hasEligibility &&
    !form.hasAcademic &&
    !form.hasLanguage &&
    !form.hasFinancial;

  function handleSubmit(event) {
    event.preventDefault();
    const payload = {};

    if (form.applyEligibility) {
      payload.eligibility_profile = {
        nationality: form.eligibility.nationality.trim() || null,
        country_of_residence:
          form.eligibility.country_of_residence.trim() || null,
        financial_need_declared: form.eligibility.financial_need_declared,
      };
    }

    if (form.applyAcademic) {
      payload.academic_record = {
        qualification: form.academic.qualification.trim(),
        institution_name: form.academic.institution_name.trim(),
        field_of_study: form.academic.field_of_study.trim() || null,
        grading_system: form.academic.grading_system.trim(),
        score: Number(form.academic.score),
        maximum_score: Number(form.academic.maximum_score),
        graduation_year: form.academic.graduation_year
          ? Number(form.academic.graduation_year)
          : null,
        is_current: false,
      };
    }

    if (form.applyLanguage) {
      payload.language_test = {
        test_type: form.language.test_type,
        score_format: detectScoreFormat(
          form.language.test_type,
          form.language.test_date
        ),
        test_date: form.language.test_date,
        overall_score: Number(form.language.overall_score),
        listening_score: form.language.listening_score
          ? Number(form.language.listening_score)
          : null,
        reading_score: form.language.reading_score
          ? Number(form.language.reading_score)
          : null,
        writing_score: form.language.writing_score
          ? Number(form.language.writing_score)
          : null,
        speaking_score: form.language.speaking_score
          ? Number(form.language.speaking_score)
          : null,
      };
    }

    onApply(extraction.document_id, payload);
  }

  return createPortal(
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-sm"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl ring-1 ring-slate-200">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
              <Sparkles size={20} />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                Review extracted details
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Detected type:{" "}
                <span className="font-semibold capitalize text-indigo-700">
                  {String(extraction.document_type || "unknown").replaceAll(
                    "_",
                    " "
                  )}
                </span>
                . Confirm or edit before saving to the student profile.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X size={18} />
          </button>
        </div>

        {errorMessage && (
          <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-xs font-medium text-red-700">
            {errorMessage}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {nothingDetected && (
            <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              No structured academic, language, or eligibility fields were
              detected in this document. You can still review and approve it in
              the document panel.
            </div>
          )}

          {form.hasFinancial && (
            <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4">
              <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                <Landmark size={16} className="text-emerald-700" />
                Financial / income summary
              </div>
              <div className="mt-3 grid gap-3 sm:grid-cols-3">
                {form.financial.co_applicant_name && (
                  <div className="rounded-lg bg-white p-2.5 ring-1 ring-emerald-100">
                    <p className="text-[11px] font-semibold uppercase text-slate-500">
                      Co-applicant
                    </p>
                    <p className="mt-0.5 text-sm font-medium text-slate-900">
                      {form.financial.co_applicant_name}
                    </p>
                  </div>
                )}
                {form.financial.annual_income && (
                  <div className="rounded-lg bg-white p-2.5 ring-1 ring-emerald-100">
                    <p className="text-[11px] font-semibold uppercase text-slate-500">
                      Annual income
                    </p>
                    <p className="mt-0.5 text-sm font-medium text-slate-900">
                      {form.financial.annual_income}
                    </p>
                  </div>
                )}
                {form.financial.financial_year && (
                  <div className="rounded-lg bg-white p-2.5 ring-1 ring-emerald-100">
                    <p className="text-[11px] font-semibold uppercase text-slate-500">
                      Financial year
                    </p>
                    <p className="mt-0.5 text-sm font-medium text-slate-900">
                      {form.financial.financial_year}
                    </p>
                  </div>
                )}
                {form.financial.bank_name && (
                  <div className="rounded-lg bg-white p-2.5 ring-1 ring-emerald-100">
                    <p className="text-[11px] font-semibold uppercase text-slate-500">
                      Bank
                    </p>
                    <p className="mt-0.5 text-sm font-medium text-slate-900">
                      {form.financial.bank_name}
                    </p>
                  </div>
                )}
              </div>
              <p className="mt-2.5 text-[11px] text-slate-600">
                Saved with the document record for loan review &amp;
                verification.
              </p>
            </div>
          )}

          {form.hasEligibility && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
              <label className="flex cursor-pointer items-center gap-2 text-sm font-bold text-slate-900">
                <input
                  type="checkbox"
                  checked={form.applyEligibility}
                  onChange={(e) =>
                    setForm((p) => ({
                      ...p,
                      applyEligibility: e.target.checked,
                    }))
                  }
                  className="h-4 w-4 rounded border-slate-300 text-indigo-600"
                />
                <UserCheck size={16} className="text-indigo-600" />
                Scholarship eligibility profile
              </label>
              {form.applyEligibility && (
                <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <Field label="Nationality">
                    <input
                      value={form.eligibility.nationality}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          eligibility: {
                            ...p.eligibility,
                            nationality: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Country of residence">
                    <input
                      value={form.eligibility.country_of_residence}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          eligibility: {
                            ...p.eligibility,
                            country_of_residence: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <label className="flex items-center gap-2 text-xs font-medium text-slate-700 sm:col-span-2">
                    <input
                      type="checkbox"
                      checked={form.eligibility.financial_need_declared}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          eligibility: {
                            ...p.eligibility,
                            financial_need_declared: e.target.checked,
                          },
                        }))
                      }
                      className="h-3.5 w-3.5 rounded border-slate-300 text-indigo-600"
                    />
                    Financial need declared
                  </label>
                </div>
              )}
            </div>
          )}

          {form.hasAcademic && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
              <label className="flex cursor-pointer items-center gap-2 text-sm font-bold text-slate-900">
                <input
                  type="checkbox"
                  checked={form.applyAcademic}
                  onChange={(e) =>
                    setForm((p) => ({ ...p, applyAcademic: e.target.checked }))
                  }
                  className="h-4 w-4 rounded border-slate-300 text-indigo-600"
                />
                <GraduationCap size={16} className="text-indigo-600" />
                Academic record
              </label>
              {form.applyAcademic && (
                <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <Field label="Qualification">
                    <input
                      required
                      value={form.academic.qualification}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            qualification: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Institution">
                    <input
                      required
                      value={form.academic.institution_name}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            institution_name: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Field of study">
                    <input
                      value={form.academic.field_of_study}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            field_of_study: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Grading system">
                    <input
                      required
                      value={form.academic.grading_system}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            grading_system: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Score / CGPA">
                    <input
                      required
                      type="number"
                      step="0.01"
                      value={form.academic.score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: { ...p.academic, score: e.target.value },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Maximum score">
                    <input
                      required
                      type="number"
                      step="0.01"
                      value={form.academic.maximum_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            maximum_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Graduation year">
                    <input
                      type="number"
                      value={form.academic.graduation_year}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          academic: {
                            ...p.academic,
                            graduation_year: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                </div>
              )}
            </div>
          )}

          {form.hasLanguage && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4">
              <label className="flex cursor-pointer items-center gap-2 text-sm font-bold text-slate-900">
                <input
                  type="checkbox"
                  checked={form.applyLanguage}
                  onChange={(e) =>
                    setForm((p) => ({ ...p, applyLanguage: e.target.checked }))
                  }
                  className="h-4 w-4 rounded border-slate-300 text-indigo-600"
                />
                <Languages size={16} className="text-indigo-600" />
                Language test
              </label>
              {form.applyLanguage && (
                <div className="mt-3 grid gap-3 sm:grid-cols-3">
                  <Field label="Test type">
                    <select
                      value={form.language.test_type}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: { ...p.language, test_type: e.target.value },
                        }))
                      }
                      className={inputCls}
                    >
                      <option value="ielts">IELTS</option>
                      <option value="toefl">TOEFL</option>
                      <option value="pte">PTE</option>
                    </select>
                  </Field>
                  <Field label="Test date">
                    <input
                      required
                      type="date"
                      value={form.language.test_date}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: { ...p.language, test_date: e.target.value },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Overall score">
                    <input
                      required
                      type="number"
                      step="0.5"
                      value={form.language.overall_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: {
                            ...p.language,
                            overall_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Listening">
                    <input
                      type="number"
                      step="0.5"
                      value={form.language.listening_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: {
                            ...p.language,
                            listening_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Reading">
                    <input
                      type="number"
                      step="0.5"
                      value={form.language.reading_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: {
                            ...p.language,
                            reading_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Writing">
                    <input
                      type="number"
                      step="0.5"
                      value={form.language.writing_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: {
                            ...p.language,
                            writing_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                  <Field label="Speaking">
                    <input
                      type="number"
                      step="0.5"
                      value={form.language.speaking_score}
                      onChange={(e) =>
                        setForm((p) => ({
                          ...p,
                          language: {
                            ...p.language,
                            speaking_score: e.target.value,
                          },
                        }))
                      }
                      className={inputCls}
                    />
                  </Field>
                </div>
              )}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-end gap-3 border-t border-slate-100 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              Close
            </button>
            {!nothingDetected && (
              <button
                type="submit"
                disabled={nothingSelected || isSubmitting}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-5 py-2 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
              >
                {isSubmitting ? (
                  <Loader2 size={15} className="animate-spin" />
                ) : (
                  <CheckCircle2 size={15} />
                )}
                Approve &amp; apply to profile
              </button>
            )}
          </div>
        </form>
      </div>
    </div>,
    document.body
  );
}
