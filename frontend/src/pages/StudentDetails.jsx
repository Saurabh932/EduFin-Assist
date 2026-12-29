import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "react-router-dom";
import {
  ArrowLeft,
  FileText,
  Upload,
  Sparkles,
  RefreshCw,
  CheckCircle2,
  Eye,
  AlertCircle,
  Target,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

import { studentService } from "../services/studentService";
import { documentService } from "../services/documentService";
import StatusBadge from "../components/ui/StatusBadge";

export default function StudentDetails() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [selectedFile, setSelectedFile] = useState(null);
  const [actionError, setActionError] = useState("");
  const [activeExtraction, setActiveExtraction] = useState(null);
  const [correctedData, setCorrectedData] = useState("");
  const [reviewerName, setReviewerName] = useState("Demo Counsellor");
  const [reviewComments, setReviewComments] = useState("");

  const studentQuery = useQuery({
    queryKey: ["student", studentId],
    queryFn: () => studentService.getById(studentId),
  });

  const documentsQuery = useQuery({
    queryKey: ["documents", studentId],
    queryFn: () => documentService.getByStudent(studentId),
  });

  const refreshDocuments = () => {
    queryClient.invalidateQueries({
      queryKey: ["documents", studentId],
    });
  };

  const uploadMutation = useMutation({
    mutationFn: () => documentService.upload(studentId, selectedFile),
    onSuccess: () => {
      setSelectedFile(null);
      setActionError("");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "Document upload failed."
      );
    },
  });

  const processMutation = useMutation({
    mutationFn: documentService.process,
    onSuccess: refreshDocuments,
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "Document processing failed."
      );
      refreshDocuments();
    },
  });

  const extractionMutation = useMutation({
    mutationFn: documentService.extract,
    onSuccess: (data) => {
      setActiveExtraction(data);
      setCorrectedData(JSON.stringify(data.extracted_data, null, 2));
      setActionError("");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "AI extraction failed."
      );
    },
  });

  const reviewMutation = useMutation({
    mutationFn: ({ documentId, payload }) =>
      documentService.review(documentId, payload),
    onSuccess: () => {
      setActiveExtraction(null);
      setActionError("");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "Review submission failed."
      );
    },
  });

  const student = studentQuery.data;
  const documents = documentsQuery.data || [];

  function handleUpload(event) {
    event.preventDefault();

    if (!selectedFile) {
      setActionError("Please select a PDF or DOCX file.");
      return;
    }

    const allowed = [".pdf", ".docx"];
    const extension = selectedFile.name
      .slice(selectedFile.name.lastIndexOf("."))
      .toLowerCase();

    if (!allowed.includes(extension)) {
      setActionError("Only PDF and DOCX files are supported.");
      return;
    }

    setActionError("");
    uploadMutation.mutate();
  }

  async function openExtraction(documentId) {
    try {
      setActionError("");
      const result = await documentService.getExtraction(documentId);
      setActiveExtraction(result);
      setCorrectedData(JSON.stringify(result.extracted_data, null, 2));
    } catch (error) {
      setActionError(
        error.response?.data?.detail || "Could not load extraction."
      );
    }
  }

  function submitReview(documentId, decision) {
    let corrected = null;

    if (decision === "corrected") {
      try {
        corrected = JSON.parse(correctedData);
      } catch {
        setActionError("Corrected data must be valid JSON.");
        return;
      }
    }

    reviewMutation.mutate({
      documentId,
      payload: {
        decision,
        reviewer_name: reviewerName,
        comments: reviewComments || null,
        corrected_data: corrected,
      },
    });
  }

  if (studentQuery.isLoading) {
    return <p className="text-sm text-slate-500">Loading student profile...</p>;
  }

  if (studentQuery.isError || !student) {
    return (
      <div className="rounded-xl bg-red-50 p-5 text-sm text-red-700">
        Student could not be found.
      </div>
    );
  }

  return (
    <div className="space-y-7">
      <button
        onClick={() => navigate("/students")}
        className="flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to students
      </button>

      <section className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-indigo-50 text-xl font-bold text-indigo-700">
              {student.first_name?.[0]}
              {student.last_name?.[0]}
            </div>

            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-indigo-600">
                Student profile
              </p>
              <h1 className="mt-1 text-2xl font-bold text-slate-900">
                {student.first_name} {student.last_name}
              </h1>
              <p className="mt-1 text-sm text-slate-500">
                {student.email || "No email provided"}
              </p>
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 px-4 py-3 text-sm">
            <p className="text-xs text-slate-500">Student ID</p>
            <p className="mt-1 max-w-48 truncate font-mono text-xs text-slate-700">
              {student.id}
            </p>
          </div>

          <button
            onClick={() =>
              navigate(`/matching?studentId=${studentId}`)
            }
            className="mt-6 flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700"
          >
            <Target size={17} />
            Find matching programmes
          </button>
        </div>

        <div className="mt-7 grid gap-5 border-t border-slate-100 pt-6 sm:grid-cols-3">
          <ProfileField label="Phone" value={student.phone} />
          <ProfileField label="Current country" value={student.country} />
          <ProfileField label="Target country" value={student.target_country} />
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
            <Upload size={20} />
          </div>
          <div>
            <h2 className="font-bold text-slate-900">Upload documents</h2>
            <p className="mt-1 text-xs text-slate-500">
              Upload a student's PDF or DOCX document. Maximum size: 10 MB.
            </p>
          </div>
        </div>

        <form onSubmit={handleUpload} className="mt-6">
          <div className="rounded-xl border-2 border-dashed border-slate-200 bg-slate-50 p-7 text-center transition hover:border-indigo-300">
            <FileText className="mx-auto text-slate-400" size={32} />

            <label className="mt-4 inline-flex cursor-pointer items-center gap-2 rounded-lg bg-white px-4 py-2.5 text-sm font-semibold text-indigo-600 shadow-sm ring-1 ring-slate-200 hover:bg-indigo-50">
              Choose document
              <input
                type="file"
                accept=".pdf,.docx"
                className="hidden"
                onChange={(event) =>
                  setSelectedFile(event.target.files?.[0] || null)
                }
              />
            </label>

            <p className="mt-3 text-sm text-slate-500">
              {selectedFile
                ? selectedFile.name
                : "PDF or DOCX · Maximum 10 MB"}
            </p>
          </div>

          <div className="mt-4 flex justify-end">
            <button
              type="submit"
              disabled={!selectedFile || uploadMutation.isPending}
              className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700"
            >
              <Upload size={17} />
              {uploadMutation.isPending ? "Uploading..." : "Upload document"}
            </button>
          </div>
        </form>
      </section>

      {actionError && (
        <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle size={18} className="mt-0.5 shrink-0" />
          {actionError}
        </div>
      )}

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-100 p-6">
          <div>
            <h2 className="font-bold text-slate-900">Student documents</h2>
            <p className="mt-1 text-xs text-slate-500">
              {documents.length} uploaded documents
            </p>
          </div>

          <FileText className="text-slate-400" size={21} />
        </div>

        {documentsQuery.isLoading ? (
          <p className="p-6 text-sm text-slate-500">Loading documents...</p>
        ) : documents.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="mx-auto text-slate-300" size={34} />
            <p className="mt-3 font-semibold text-slate-700">
              No documents uploaded
            </p>
            <p className="mt-1 text-sm text-slate-500">
              Upload a document to begin processing.
            </p>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {documents.map((document) => (
              <div
                key={document.id}
                className="flex flex-wrap items-center justify-between gap-4 p-5"
              >
                <div className="flex min-w-0 items-center gap-3">
                  <div className="rounded-xl bg-slate-100 p-3 text-slate-600">
                    <FileText size={20} />
                  </div>

                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-slate-800">
                      {document.original_filename}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {document.document_type.replaceAll("_", " ")} ·{" "}
                      {(document.file_size / 1024).toFixed(1)} KB
                    </p>
                    <div className="mt-2">
                      <StatusBadge status={document.status} />
                    </div>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {document.status === "uploaded" && (
                    <ActionButton
                      onClick={() => processMutation.mutate(document.id)}
                      loading={
                        processMutation.isPending &&
                        processMutation.variables === document.id
                      }
                      icon={RefreshCw}
                    >
                      Extract text
                    </ActionButton>
                  )}

                  {document.status === "parsed" && (
                    <ActionButton
                      onClick={() => extractionMutation.mutate(document.id)}
                      loading={
                        extractionMutation.isPending &&
                        extractionMutation.variables === document.id
                      }
                      icon={Sparkles}
                    >
                      Run AI extraction
                    </ActionButton>
                  )}

                  {document.status === "review_required" && (
                    <ActionButton
                      onClick={() => openExtraction(document.id)}
                      icon={Eye}
                    >
                      Review extraction
                    </ActionButton>
                  )}

                  {["approved", "corrected", "rejected"].includes(
                    document.status
                  ) && (
                    <span className="flex items-center gap-1 text-xs font-medium text-slate-500">
                      <CheckCircle2 size={15} />
                      Review submitted
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {activeExtraction && (
        <section className="rounded-2xl border border-indigo-200 bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-indigo-50 p-3 text-indigo-600">
                <Sparkles size={20} />
              </div>
              <div>
                <h2 className="font-bold text-slate-900">
                  AI extraction review
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Check extracted information against the original document.
                </p>
              </div>
            </div>

            <button
              onClick={() => setActiveExtraction(null)}
              className="text-sm font-medium text-slate-500 hover:text-slate-900"
            >
              Close
            </button>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <ReviewInfo
              label="Document type"
              value={activeExtraction.document_type}
            />
            <ReviewInfo
              label="AI model"
              value={activeExtraction.model_name || "Not available"}
            />
          </div>

          {activeExtraction.missing_fields?.length > 0 && (
            <div className="mt-5 rounded-xl bg-amber-50 p-4">
              <p className="text-sm font-semibold text-amber-800">
                Missing fields
              </p>
              <p className="mt-2 text-sm text-amber-700">
                {activeExtraction.missing_fields.join(", ")}
              </p>
            </div>
          )}

          {activeExtraction.inconsistencies?.length > 0 && (
            <div className="mt-4 rounded-xl bg-red-50 p-4">
              <p className="text-sm font-semibold text-red-800">
                Potential inconsistencies
              </p>
              <pre className="mt-2 whitespace-pre-wrap text-xs text-red-700">
                {JSON.stringify(activeExtraction.inconsistencies, null, 2)}
              </pre>
            </div>
          )}

          <div className="mt-6">
            <label className="mb-2 block text-sm font-semibold text-slate-800">
              Extracted information (JSON)
            </label>
            <textarea
              rows={14}
              value={correctedData}
              onChange={(event) => setCorrectedData(event.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50 p-4 font-mono text-xs leading-6 outline-none focus:border-indigo-400"
            />
            <p className="mt-2 text-xs text-slate-500">
              Edit the JSON only when corrections are necessary. Confirm
              values against the source document.
            </p>
          </div>

          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Reviewer name
              </label>
              <input
                value={reviewerName}
                onChange={(event) => setReviewerName(event.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-400"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Review comments
              </label>
              <input
                value={reviewComments}
                onChange={(event) => setReviewComments(event.target.value)}
                placeholder="Optional comments..."
                className="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-400"
              />
            </div>
          </div>

          <div className="mt-6 flex flex-wrap justify-end gap-3 border-t border-slate-100 pt-5">
            <button
              onClick={() =>
                submitReview(activeExtraction.document_id, "rejected")
              }
              disabled={reviewMutation.isPending}
              className="rounded-xl border border-red-200 px-4 py-2.5 text-sm font-semibold text-red-600 hover:bg-red-50"
            >
              Reject
            </button>

            <button
              onClick={() =>
                submitReview(activeExtraction.document_id, "corrected")
              }
              disabled={reviewMutation.isPending || !reviewerName.trim()}
              className="rounded-xl border border-indigo-200 px-4 py-2.5 text-sm font-semibold text-indigo-700 hover:bg-indigo-50"
            >
              Save corrections
            </button>

            <button
              onClick={() =>
                submitReview(activeExtraction.document_id, "approved")
              }
              disabled={reviewMutation.isPending || !reviewerName.trim()}
              className="rounded-xl bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-700"
            >
              Approve
            </button>
          </div>
        </section>
      )}
    </div>
  );
}

function ProfileField({ label, value }) {
  return (
    <div>
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-sm font-semibold text-slate-800">
        {value || "Not provided"}
      </p>
    </div>
  );
}

function ReviewInfo({ label, value }) {
  return (
    <div className="rounded-xl bg-slate-50 p-4">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-sm font-semibold capitalize text-slate-800">
        {value}
      </p>
    </div>
  );
}

function ActionButton({ children, onClick, loading, icon: Icon }) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
    >
      <Icon size={15} />
      {loading ? "Working..." : children}
    </button>
  );
}