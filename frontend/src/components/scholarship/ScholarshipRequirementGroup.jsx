import { useQuery } from "@tanstack/react-query";
import { AlertCircle, ClipboardCheck } from "lucide-react";

import { scholarshipService } from "../../services/scholarshipService";

export default function ScholarshipRequirementGroup({ group }) {
  const requirementsQuery = useQuery({
    queryKey: ["scholarship-requirements", group.id],
    queryFn: () => scholarshipService.getRequirements(group.id),
  });

  const requirements = requirementsQuery.data || [];

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-xs font-bold uppercase tracking-wide text-indigo-600">
            {group.category}
          </p>

          <h3 className="mt-1 text-base font-bold text-slate-900">
            {group.group_name}
          </h3>

          {group.description && (
            <p className="mt-2 text-sm leading-6 text-slate-500">
              {group.description}
            </p>
          )}
        </div>

        <ClipboardCheck className="text-indigo-500" size={21} />
      </div>

      <div className="mt-4 border-t border-slate-100 pt-4">
        {requirementsQuery.isLoading ? (
          <p className="text-sm text-slate-500">
            Loading requirements...
          </p>
        ) : requirementsQuery.isError ? (
          <p className="text-sm text-red-600">
            Could not load requirements.
          </p>
        ) : requirements.length === 0 ? (
          <p className="text-sm text-slate-500">
            No individual requirements have been configured.
          </p>
        ) : (
          <div className="space-y-4">
            {requirements.map((requirement) => (
              <div
                key={requirement.id}
                className="flex items-start gap-3"
              >
                <div className="mt-0.5 rounded-lg bg-slate-100 p-2 text-slate-500">
                  <AlertCircle size={15} />
                </div>

                <div className="min-w-0">
                  <p className="text-sm font-semibold capitalize text-slate-800">
                    {requirement.requirement_type.replaceAll("_", " ")}
                  </p>

                  {requirement.description && (
                    <p className="mt-1 text-sm leading-6 text-slate-600">
                      {requirement.description}
                    </p>
                  )}

                  {requirement.minimum_score != null && (
                    <p className="mt-1 text-xs text-slate-500">
                      Minimum score: {requirement.minimum_score}
                      {requirement.maximum_score != null
                        ? ` / ${requirement.maximum_score}`
                        : ""}
                    </p>
                  )}

                  {requirement.qualification && (
                    <p className="mt-1 text-xs text-slate-500">
                      Qualification: {requirement.qualification}
                    </p>
                  )}

                  {requirement.field_of_study && (
                    <p className="mt-1 text-xs text-slate-500">
                      Field: {requirement.field_of_study}
                    </p>
                  )}

                  {requirement.nationality && (
                    <p className="mt-1 text-xs text-slate-500">
                      Nationality: {requirement.nationality}
                    </p>
                  )}

                  {requirement.residency_country && (
                    <p className="mt-1 text-xs text-slate-500">
                      Residency: {requirement.residency_country}
                    </p>
                  )}

                  {requirement.requires_financial_need && (
                    <p className="mt-1 text-xs text-slate-500">
                      Financial need must be demonstrated.
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="mt-4 flex flex-wrap gap-3 border-t border-slate-100 pt-3 text-xs text-slate-500">
        {group.source_name && <span>Source: {group.source_name}</span>}
        {group.last_verified_at && (
          <span>
            Verified:{" "}
            {new Date(group.last_verified_at).toLocaleDateString("en-IN")}
          </span>
        )}
        {group.source_url && (
          <a
            href={group.source_url}
            target="_blank"
            rel="noreferrer"
            className="font-semibold text-indigo-600 hover:text-indigo-800"
          >
            View policy source
          </a>
        )}
      </div>
    </section>
  );
}