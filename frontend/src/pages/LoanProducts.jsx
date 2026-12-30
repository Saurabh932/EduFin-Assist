import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  Landmark,
  Search,
  SlidersHorizontal,
  ShieldCheck,
  AlertCircle,
  ExternalLink,
  Scale,
} from "lucide-react";

import { financeService } from "../services/financeService";

function triStateLabel(value) {
  if (value === true) return "Required";
  if (value === false) return "Not required";
  return "Unknown";
}

function formatRate(product) {
  if (product.interest_rate_min == null && product.interest_rate_max == null) {
    return "Unknown";
  }
  if (
    product.interest_rate_min != null &&
    product.interest_rate_max != null &&
    product.interest_rate_min !== product.interest_rate_max
  ) {
    return `${product.interest_rate_min}% – ${product.interest_rate_max}%`;
  }
  return `${product.interest_rate_min ?? product.interest_rate_max}%`;
}

export default function LoanProducts() {
  const [search, setSearch] = useState("");
  const [country, setCountry] = useState("");
  const [collateral, setCollateral] = useState("");

  const productsQuery = useQuery({
    queryKey: ["loan-products", search, country, collateral],
    queryFn: () =>
      financeService.getLoanProducts({
        search: search.trim() || undefined,
        target_country: country.trim() || undefined,
        collateral_required:
          collateral === "true" ? true : collateral === "false" ? false : undefined,
      }),
  });

  const products = productsQuery.data || [];

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
            Financial Intelligence
          </p>
          <h1 className="mt-1.5 text-3xl font-bold text-slate-900">
            Education loan products
          </h1>
          <p className="mt-1.5 text-sm text-slate-500">
            Compare lender policies, rates, fees, collateral, and co-applicant
            terms with explicit source provenance.
          </p>
        </div>

        <Link
          to="/loan-comparison"
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          <Scale size={16} />
          Compare for student
        </Link>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="grid gap-4 md:grid-cols-3">
          <div className="relative">
            <Search
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search lender or product..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-4 text-sm outline-none focus:border-indigo-400 focus:bg-white"
            />
          </div>

          <div className="relative">
            <SlidersHorizontal
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={country}
              onChange={(e) => setCountry(e.target.value)}
              placeholder="Filter by target country..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2.5 pl-10 pr-4 text-sm outline-none focus:border-indigo-400 focus:bg-white"
            />
          </div>

          <select
            value={collateral}
            onChange={(e) => setCollateral(e.target.value)}
            className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm outline-none focus:border-indigo-400 focus:bg-white"
          >
            <option value="">All collateral types</option>
            <option value="false">Unsecured (no collateral)</option>
            <option value="true">Secured (collateral required)</option>
          </select>
        </div>
      </section>

      {productsQuery.isLoading ? (
        <p className="rounded-xl bg-white p-8 text-center text-sm text-slate-500">
          Loading loan products...
        </p>
      ) : productsQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          Could not load loan products. Check that the backend is running.
        </div>
      ) : products.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <Landmark className="mx-auto text-slate-300" size={36} />
          <p className="mt-3 font-semibold text-slate-700">
            No loan products found
          </p>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {products.map((product) => {
            const verified = Boolean(
              product.source_url && product.last_verified_at
            );
            return (
              <article
                key={product.id}
                className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                    <Landmark size={20} />
                  </div>

                  <span
                    className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ${
                      verified
                        ? "bg-emerald-50 text-emerald-700 ring-emerald-200"
                        : "bg-amber-50 text-amber-800 ring-amber-200"
                    }`}
                  >
                    {verified ? <ShieldCheck size={12} /> : <AlertCircle size={12} />}
                    {verified ? "Source verified" : "Needs verification"}
                  </span>
                </div>

                <h3 className="mt-4 text-base font-bold text-slate-900">
                  {product.name}
                </h3>
                <p className="mt-0.5 text-xs text-slate-500">
                  {product.lender_name} · {product.target_country || "Any destination"}
                </p>

                <dl className="mt-4 grid grid-cols-2 gap-3 border-t border-slate-100 pt-4 text-xs">
                  <div>
                    <dt className="text-slate-400">Interest rate</dt>
                    <dd className="mt-0.5 font-semibold capitalize text-slate-800">
                      {formatRate(product)} ({product.interest_rate_type})
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-400">Loan range</dt>
                    <dd className="mt-0.5 font-semibold text-slate-800">
                      {product.currency}{" "}
                      {product.min_amount != null
                        ? Number(product.min_amount).toLocaleString()
                        : "0"}{" "}
                      –{" "}
                      {product.max_amount != null
                        ? Number(product.max_amount).toLocaleString()
                        : "—"}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-400">Collateral</dt>
                    <dd className="mt-0.5 font-semibold text-slate-800">
                      {triStateLabel(product.collateral_required)}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-400">Co-applicant</dt>
                    <dd className="mt-0.5 font-semibold text-slate-800">
                      {triStateLabel(product.co_applicant_required)}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-400">Tenure / Moratorium</dt>
                    <dd className="mt-0.5 font-semibold text-slate-800">
                      {product.repayment_tenure_months
                        ? `${product.repayment_tenure_months} mo`
                        : "Unknown"}{" "}
                      /{" "}
                      {product.moratorium_months != null
                        ? `${product.moratorium_months} mo`
                        : "—"}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-slate-400">Processing fee</dt>
                    <dd className="mt-0.5 font-semibold text-slate-800">
                      {product.processing_fee_percent != null
                        ? `${product.processing_fee_percent}%`
                        : "Unknown"}
                      {product.processing_fee_fixed != null
                        ? ` + ${product.currency} ${product.processing_fee_fixed}`
                        : ""}
                    </dd>
                  </div>
                </dl>

                <div className="mt-auto flex items-center justify-between border-t border-slate-100 pt-4 text-xs">
                  <span className="text-slate-500">
                    {product.policy_version
                      ? `Policy v${product.policy_version}`
                      : "Unversioned"}
                  </span>

                  {product.source_url ? (
                    <a
                      href={product.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-semibold text-indigo-600 hover:text-indigo-800"
                    >
                      Source <ExternalLink size={12} />
                    </a>
                  ) : (
                    <span className="text-amber-700">No source link</span>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
