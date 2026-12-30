import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { studentService } from "../services/studentService";
import { universityService } from "../services/universityService";
import { scholarshipService } from "../services/scholarshipService";
import { financeService } from "../services/financeService";
import { assessmentService } from "../services/assessmentService";
import knowledgeService from "../services/knowledgeService";
import ActionMenu from "../components/ui/ActionMenu";
import CountUp from "../components/ui/CountUp";

export default function Dashboard() {
  const navigate = useNavigate();

  const studentsQuery = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });
  const universitiesQuery = useQuery({
    queryKey: ["universities", "", ""],
    queryFn: () => universityService.getUniversities({ limit: 100, offset: 0 }),
  });
  const scholarshipsQuery = useQuery({
    queryKey: ["scholarships", "", ""],
    queryFn: () => scholarshipService.getScholarships({ limit: 100, offset: 0 }),
  });
  const loansQuery = useQuery({
    queryKey: ["loan-products", "", "", ""],
    queryFn: () => financeService.getLoanProducts({ limit: 100, offset: 0 }),
  });
  const assessmentsQuery = useQuery({
    queryKey: ["assessments", ""],
    queryFn: () => assessmentService.list(),
  });
  const knowledgeQuery = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
  });

  const students = studentsQuery.data || [];
  const universities = universitiesQuery.data || [];
  const scholarships = scholarshipsQuery.data || [];
  const loanProducts = loansQuery.data || [];
  const assessments = assessmentsQuery.data || [];
  const knowledgeCount = knowledgeQuery.data?.items?.length ?? 0;

  const awaitingReviewCount = assessments.filter(
    (a) => a.status === "awaiting_review"
  ).length;
  const studentsWithProfile = students.filter(
    (s) => s.nationality && s.country_of_residence
  ).length;
  const profilePct =
    students.length > 0
      ? Math.round((studentsWithProfile / students.length) * 100)
      : 0;

  const studentNameById = Object.fromEntries(
    students.map((s) => [s.id, `${s.first_name} ${s.last_name}`])
  );

  const recentStudents = [...students]
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 5);

  const recentAssessments = assessments.slice(0, 5);

  const chartData = useMemo(() => {
    const sList = studentsQuery.data || [];
    const schList = scholarshipsQuery.data || [];
    const loanList = loansQuery.data || [];
    const countBy = (items, getter) => {
      const map = new Map();
      for (const item of items) {
        const key = getter(item) || "Unspecified";
        map.set(key, (map.get(key) || 0) + 1);
      }
      return [...map.entries()]
        .map(([name, count]) => ({ name, count }))
        .sort((a, b) => b.count - a.count);
    };

    const byTargetCountry = countBy(sList, (s) => s.target_country);
    const scholarshipsByCountry = countBy(schList, (s) => s.country);

    // Combine demand & supply on shared country axis for one meaningful comparison
    const studentMap = new Map(byTargetCountry.map((d) => [d.name, d.count]));
    const scholarshipMap = new Map(
      scholarshipsByCountry.map((d) => [d.name, d.count])
    );
    const allCountries = [
      ...new Set([...studentMap.keys(), ...scholarshipMap.keys()]),
    ];
    const demandVsSupply = allCountries
      .map((name) => ({
        name,
        short: name === "United Kingdom" ? "UK" : name === "United States" ? "USA" : name,
        students: studentMap.get(name) || 0,
        scholarships: scholarshipMap.get(name) || 0,
      }))
      .sort((a, b) => b.students + b.scholarships - (a.students + a.scholarships));

    const ratedLoans = loanList.filter((l) => l.interest_rate_min != null);
    const loanRates = ratedLoans
      .map((l) => ({
        id: l.id,
        name: l.name
          .replace(/\s*\([A-Z]{3}\)\s*/g, "")
          .replace(/\s*\(Demo\)\s*/gi, "")
          .trim(),
        lender: l.lender_name,
        currency: l.currency,
        min: Number(l.interest_rate_min),
        max: Number(l.interest_rate_max ?? l.interest_rate_min),
      }))
      .sort((a, b) => a.min - b.min)
      .slice(0, 6);

    const lowestLoan = loanRates[0];
    const maxLoanScale = 16;

    return {
      demandVsSupply,
      loanRates,
      maxLoanScale,
      topDestination: byTargetCountry[0],
      topScholarshipCountry: scholarshipsByCountry[0],
      lowestLoan,
    };
  }, [studentsQuery.data, scholarshipsQuery.data, loansQuery.data]);

  return (
    <div className="stagger space-y-6">
      <section className="relative z-40 flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Overview
        </h1>

        <div className="flex flex-wrap items-center gap-2">
          <ActionMenu
            label="Quick actions"
            items={[
              {
                label: "Run assessment",
                onSelect: () => navigate("/assessments"),
              },
              {
                label: "Programme matching",
                onSelect: () => navigate("/matching"),
              },
              {
                label: "Scholarship matching",
                onSelect: () => navigate("/scholarship-matching"),
              },
              {
                label: "Loan comparison",
                onSelect: () => navigate("/loan-comparison"),
              },
              {
                label: "Assistant",
                onSelect: () => navigate("/knowledge/assistant"),
              },
            ]}
          />
          <button
            onClick={() => navigate("/students")}
            className="rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
          >
            Add student
          </button>
        </div>
      </section>

      {/* Clean single-layer KPI strip with count-up numerals (no sparklines/progress) */}
      <section className="grid overflow-hidden rounded-2xl bg-white sm:grid-cols-2 lg:grid-cols-5">
        <MetricColumn
          label="Total students"
          value={studentsQuery.isLoading ? null : students.length}
          badge={`${profilePct}% complete`}
          meta={`${knowledgeCount} docs`}
          tone="emerald"
          onClick={() => navigate("/students")}
        />
        <MetricColumn
          label="Universities"
          value={universitiesQuery.isLoading ? null : universities.length}
          badge="Active"
          meta="Catalogue"
          tone="blue"
          divided
          onClick={() => navigate("/universities")}
        />
        <MetricColumn
          label="Scholarships"
          value={scholarshipsQuery.isLoading ? null : scholarships.length}
          badge="Open"
          meta="Eligible rules"
          tone="emerald"
          divided
          onClick={() => navigate("/scholarships")}
        />
        <MetricColumn
          label="Loan products"
          value={loansQuery.isLoading ? null : loanProducts.length}
          badge="Tracked"
          meta="Source-backed"
          tone="neutral"
          divided
          onClick={() => navigate("/loans")}
        />
        <MetricColumn
          label="Awaiting review"
          value={assessmentsQuery.isLoading ? null : awaitingReviewCount}
          badge={`${assessments.length} total`}
          meta="Checkpoints"
          tone={awaitingReviewCount > 0 ? "amber" : "neutral"}
          divided
          onClick={() => navigate("/assessments")}
        />
      </section>

      {/* Balanced 7/5 analytics row: combined demand vs supply + floating loan range bars */}
      <section className="grid gap-5 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <ChartCard
            title="Student demand vs. scholarship supply"
            legend={[
              { label: "Students", color: "#5b8def" },
              { label: "Scholarships", color: "#34b89a" },
            ]}
            insight={
              chartData.topDestination && chartData.topScholarshipCountry
                ? `${chartData.topDestination.name} leads student demand (${chartData.topDestination.count}), while ${chartData.topScholarshipCountry.name} offers the largest scholarship pool (${chartData.topScholarshipCountry.count}).`
                : "Add student target countries and scholarships to compare demand against supply."
            }
          >
            <ResponsiveContainer width="100%" height={260}>
              <BarChart
                data={chartData.demandVsSupply}
                margin={{ top: 18, right: 8, left: -12, bottom: 0 }}
                barGap={6}
              >
                <defs>
                  <linearGradient id="barStudents" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#5b8def" stopOpacity="0.95" />
                    <stop offset="100%" stopColor="#5b8def" stopOpacity="0.55" />
                  </linearGradient>
                  <linearGradient id="barScholarships" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#34b89a" stopOpacity="0.95" />
                    <stop offset="100%" stopColor="#34b89a" stopOpacity="0.55" />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="rgba(148,163,184,0.16)"
                  vertical={false}
                />
                <XAxis
                  dataKey="short"
                  tick={{ fontSize: 12, fill: "#8b92a0" }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{ fontSize: 11, fill: "#8b92a0" }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: "rgba(148,163,184,0.06)", radius: 8 }}
                  contentStyle={{
                    borderRadius: 10,
                    border: "none",
                    background: "#1c1c1f",
                    color: "#f4f4f5",
                    fontSize: 12,
                  }}
                />
                <Bar
                  dataKey="students"
                  name="Students"
                  fill="url(#barStudents)"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={26}
                >
                  <LabelList
                    dataKey="students"
                    position="top"
                    style={{ fontSize: 10, fill: "#8b92a0", fontWeight: 600 }}
                  />
                </Bar>
                <Bar
                  dataKey="scholarships"
                  name="Scholarships"
                  fill="url(#barScholarships)"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={26}
                >
                  <LabelList
                    dataKey="scholarships"
                    position="top"
                    style={{ fontSize: 10, fill: "#8b92a0", fontWeight: 600 }}
                  />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        <div className="lg:col-span-5">
          <ChartCard
            title="Loan rate ranges (%)"
            legend={[{ label: "0 – 16% APR", color: "#5b8def" }]}
            insight={
              chartData.lowestLoan
                ? `Lowest starting rate is ${chartData.lowestLoan.min.toFixed(2)}% (${chartData.lowestLoan.name}, ${chartData.lowestLoan.currency}). Compare collateral & fees before deciding.`
                : "Add loan products with interest rates to compare borrowing costs."
            }
          >
            {chartData.loanRates.length === 0 ? (
              <div className="flex h-[260px] items-center justify-center text-xs text-slate-400">
                No rated loan products yet.
              </div>
            ) : (
              <div className="flex h-[260px] flex-col justify-between py-1">
                {chartData.loanRates.map((loan) => {
                  const leftPct = (loan.min / chartData.maxLoanScale) * 100;
                  const widthPct = Math.max(
                    ((loan.max - loan.min) / chartData.maxLoanScale) * 100,
                    3
                  );
                  return (
                    <button
                      key={loan.id}
                      type="button"
                      onClick={() => navigate("/loans")}
                      title={`${loan.lender} · ${loan.currency}`}
                      className="group rounded-lg px-2 py-1.5 text-left transition-colors hover:bg-slate-50"
                    >
                      <div className="flex items-baseline justify-between gap-2">
                        <span className="truncate text-xs font-medium text-slate-700 group-hover:text-slate-900">
                          {loan.name}
                        </span>
                        <span className="shrink-0 text-[11px] font-semibold tabular-nums text-slate-500">
                          {loan.min.toFixed(1)}–{loan.max.toFixed(1)}%
                        </span>
                      </div>
                      <div className="relative mt-1.5 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                        <div
                          className="absolute top-0 h-full rounded-full transition-all duration-300 group-hover:brightness-110"
                          style={{
                            left: `${leftPct}%`,
                            width: `${widthPct}%`,
                            background:
                              "linear-gradient(90deg, #34b89a 0%, #5b8def 100%)",
                          }}
                        />
                      </div>
                    </button>
                  );
                })}

                <div className="flex justify-between px-2 pt-1 text-[10px] tabular-nums text-slate-400">
                  <span>0%</span>
                  <span>4%</span>
                  <span>8%</span>
                  <span>12%</span>
                  <span>16%</span>
                </div>
              </div>
            )}
          </ChartCard>
        </div>
      </section>

      {/* Two balanced, clean list panels (no harsh divide-y lines) */}
      <section className="grid gap-5 lg:grid-cols-12">
        <div className="flex h-full flex-col rounded-2xl bg-white p-5 lg:col-span-6">
          <div className="mb-3 flex items-center justify-between px-2">
            <h2 className="text-sm font-semibold text-slate-900">
              Recent students
            </h2>
            <button
              onClick={() => navigate("/students")}
              className="rounded-lg px-2.5 py-1 text-xs font-medium text-slate-500 hover:bg-slate-100 hover:text-slate-900"
            >
              View all
            </button>
          </div>

          {studentsQuery.isLoading ? (
            <p className="px-2 py-6 text-xs text-slate-500">Loading...</p>
          ) : studentsQuery.isError ? (
            <p className="px-2 py-6 text-xs text-red-600">
              Could not load students.
            </p>
          ) : recentStudents.length === 0 ? (
            <p className="px-2 py-8 text-center text-xs text-slate-500">
              No students yet.
            </p>
          ) : (
            <div className="space-y-1">
              {recentStudents.map((student) => (
                <button
                  key={student.id}
                  onClick={() => navigate(`/students/${student.id}`)}
                  className="flex w-full items-center justify-between gap-3 rounded-xl px-2.5 py-2.5 text-left transition-colors hover:bg-slate-50"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-[11px] font-semibold text-slate-700">
                      {student.first_name?.[0]}
                      {student.last_name?.[0]}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-slate-800">
                        {student.first_name} {student.last_name}
                      </p>
                      <p className="truncate text-xs text-slate-500">
                        {student.email || "No email"}
                      </p>
                    </div>
                  </div>
                  <span className="shrink-0 rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600">
                    {student.target_country || "—"}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="flex h-full flex-col rounded-2xl bg-white p-5 lg:col-span-6">
          <div className="mb-3 flex items-center justify-between px-2">
            <h2 className="text-sm font-semibold text-slate-900">
              Recent assessments
            </h2>
            <button
              onClick={() => navigate("/assessments")}
              className="rounded-lg px-2.5 py-1 text-xs font-medium text-slate-500 hover:bg-slate-100 hover:text-slate-900"
            >
              Open
            </button>
          </div>

          {recentAssessments.length === 0 ? (
            <p className="px-2 py-8 text-center text-xs text-slate-500">
              No assessments run yet.
            </p>
          ) : (
            <div className="space-y-1">
              {recentAssessments.map((a) => {
                const statusClass =
                  a.status === "completed" || a.status === "approved"
                    ? "bg-emerald-50 text-emerald-700"
                    : a.status === "rejected" || a.status === "failed"
                    ? "bg-red-50 text-red-700"
                    : "bg-amber-50 text-amber-700";

                return (
                  <button
                    key={a.id}
                    onClick={() =>
                      navigate(`/assessments?studentId=${a.student_id}`)
                    }
                    className="flex w-full items-center justify-between gap-3 rounded-xl px-2.5 py-2.5 text-left transition-colors hover:bg-slate-50"
                  >
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-slate-800">
                        {studentNameById[a.student_id] ||
                          a.student_id.slice(0, 8)}
                      </p>
                      <p className="truncate text-xs text-slate-500">
                        {a.requested_capabilities.join(" · ")}
                      </p>
                    </div>
                    <span
                      className={`shrink-0 rounded-md px-2 py-0.5 text-[11px] font-semibold capitalize ${statusClass}`}
                    >
                      {a.status.replaceAll("_", " ")}
                    </span>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </section>
    </div>
  );
}

function ChartCard({ title, legend, insight, children }) {
  return (
    <div className="flex h-full flex-col rounded-2xl bg-white p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-slate-900">{title}</h2>
        {legend && (
          <div className="flex items-center gap-3 text-[11px] text-slate-500">
            {legend.map((item) => (
              <span key={item.label} className="inline-flex items-center gap-1.5">
                <span
                  className="h-2 w-2 rounded-full"
                  style={{ background: item.color }}
                />
                {item.label}
              </span>
            ))}
          </div>
        )}
      </div>
      <div className="mt-4">{children}</div>
      <p className="mt-auto pt-4 text-xs leading-5 text-slate-500">
        <strong className="font-semibold text-slate-700">Insight: </strong>
        {insight}
      </p>
    </div>
  );
}

function MetricColumn({
  label,
  value,
  badge,
  meta,
  tone = "neutral",
  divided = false,
  onClick,
}) {
  const pillMap = {
    emerald: "bg-emerald-50 text-emerald-700",
    blue: "bg-blue-50 text-blue-700",
    amber: "bg-amber-50 text-amber-700",
    neutral: "bg-slate-100 text-slate-600",
  };

  return (
    <button
      type="button"
      onClick={onClick}
      style={
        divided
          ? { boxShadow: "inset 1px 0 0 rgba(128, 128, 136, 0.14)" }
          : undefined
      }
      className="flex flex-col justify-between px-5 py-5 text-left transition-colors hover:bg-slate-50"
    >
      <p className="text-xs font-medium text-slate-500">{label}</p>

      <span className="mt-2.5 text-3xl font-semibold tabular-nums leading-none tracking-tight text-slate-900">
        {value === null ? "—" : <CountUp value={value} />}
      </span>

      <div className="mt-3.5 flex items-center gap-2">
        <span
          className={`inline-flex rounded-md px-2 py-0.5 text-[11px] font-semibold tabular-nums ${
            pillMap[tone] || pillMap.neutral
          }`}
        >
          {badge}
        </span>
        {meta && (
          <span className="truncate text-[11px] text-slate-400">{meta}</span>
        )}
      </div>
    </button>
  );
}
