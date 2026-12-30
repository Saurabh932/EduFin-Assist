import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, SlidersHorizontal, GraduationCap } from "lucide-react";

import { scholarshipService } from "../services/scholarshipService";
import ScholarshipCard from "../components/scholarship/ScholarshipCard";
import { CardGridSkeleton } from "../components/ui/Skeleton";
import EmptyState from "../components/ui/EmptyState";

export default function Scholarships() {
  const [search, setSearch] = useState("");
  const [country, setCountry] = useState("");

  const scholarshipsQuery = useQuery({
    queryKey: ["scholarships", search, country],
    queryFn: () =>
      scholarshipService.getScholarships({
        search: search.trim() || undefined,
        country: country.trim() || undefined,
        limit: 100,
        offset: 0,
      }),
  });

  const scholarships = scholarshipsQuery.data || [];

  return (
    <div className="space-y-7">
      <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
        Scholarships
      </h1>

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
              placeholder="Search scholarship or provider..."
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
          <h2 className="font-bold text-slate-900">
            Available scholarships
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            {scholarships.length} scholarships found
          </p>
        </div>

        <GraduationCap size={22} className="text-slate-400" />
      </div>

      {scholarshipsQuery.isLoading ? (
        <CardGridSkeleton count={6} />
      ) : scholarshipsQuery.isError ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">
          {scholarshipsQuery.error.response?.data?.detail ||
            "Could not load scholarships. Check that the backend is running."}
        </div>
      ) : scholarships.length === 0 ? (
        <EmptyState
          icon={GraduationCap}
          title="No scholarships found"
          description="Try changing your search or country filter."
        />
      ) : (
        <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {scholarships.map((scholarship) => (
            <ScholarshipCard
              key={scholarship.id}
              scholarship={scholarship}
            />
          ))}
        </div>
      )}
    </div>
  );
}