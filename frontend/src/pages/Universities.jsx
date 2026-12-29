
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, Building2, SlidersHorizontal } from "lucide-react";

import { universityService } from "../services/universityService";
import UniversityCard from "../components/university/UniversityCard";

export default function Universities() {
  const [search, setSearch] = useState("");
  const [country, setCountry] = useState("");

  const universitiesQuery = useQuery({
    queryKey: ["universities", search, country],
    queryFn: () =>
      universityService.getUniversities({
        search: search.trim() || undefined,
        country: country.trim() || undefined,
        limit: 100,
        offset: 0,
      }),
  });

  const universities = universitiesQuery.data || [];

  return (
    <div className="space-y-7">
      <div>
        <p className="text-sm font-semibold text-indigo-600">
          UNIVERSITY INTELLIGENCE
        </p>
        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          University catalogue
        </h1>
        <p className="mt-2 text-sm text-slate-500">
          Explore universities and their available programmes.
        </p>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="grid gap-4 md:grid-cols-2">
          <div className="relative">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search university..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-3 pl-10 pr-4 text-sm outline-none focus:border-indigo-400 focus:bg-white"
            />
          </div>

          <div className="relative">
            <SlidersHorizontal
              size={17}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={country}
              onChange={(event) => setCountry(event.target.value)}
              placeholder="Filter by country..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-3 pl-10 pr-4 text-sm outline-none focus:border-indigo-400 focus:bg-white"
            />
          </div>
        </div>
      </section>

      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-bold text-slate-900">Available universities</h2>
          <p className="mt-1 text-xs text-slate-500">
            {universities.length} universities found
          </p>
        </div>
        <Building2 className="text-slate-400" size={21} />
      </div>

      {universitiesQuery.isLoading ? (
        <p className="rounded-xl bg-white p-8 text-center text-sm text-slate-500">
          Loading universities...
        </p>
      ) : universitiesQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {universitiesQuery.error.response?.data?.detail ||
            "Could not load universities. Check that the backend is running."}
        </div>
      ) : universities.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
          <Building2 className="mx-auto text-slate-300" size={35} />
          <p className="mt-3 font-semibold text-slate-700">
            No universities found
          </p>
          <p className="mt-1 text-sm text-slate-500">
            Try changing your search or country filter.
          </p>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {universities.map((university) => (
            <UniversityCard
              key={university.id}
              university={university}
            />
          ))}
        </div>
      )}
    </div>
  );
}
