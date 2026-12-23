
import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  FileText,
  FileUp,
  RefreshCw,
  Database,
  CheckCircle2,
  AlertCircle,
  Clock,
  LoaderCircle,
  Files,
  X,
} from "lucide-react";

import knowledgeService from "../services/knowledgeService";

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDate(value) {
  return new Date(value).toLocaleString();
}

function StatusBadge({ status }) {
  const styles = {
    indexed: "bg-emerald-50 text-emerald-700",
    processing: "bg-amber-50 text-amber-700",
    uploaded: "bg-blue-50 text-blue-700",
    failed: "bg-red-50 text-red-700",
  };

  const icons = {
    indexed: CheckCircle2,
    processing: LoaderCircle,
    uploaded: Clock,
    failed: AlertCircle,
  };

  const Icon = icons[status] || Clock;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
        styles[status] || "bg-slate-100 text-slate-600"
      }`}
    >
      <Icon
        size={13}
        className={status === "processing" ? "animate-spin" : ""}
      />
      {status?.replaceAll("_", " ") || "Unknown"}
    </span>
  );
}

export default function KnowledgeBase() {
  const fileInputRef = useRef(null);
  const queryClient = useQueryClient();

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadError, setUploadError] = useState("");

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
    refetchInterval: (query) => {
      const items = query.state.data?.items || [];
      return items.some(
        (item) => item.status === "processing"
      )
        ? 3000
        : false;
    },
  });

  const uploadMutation = useMutation({
    mutationFn: knowledgeService.uploadDocument,
    onSuccess: async () => {
      setSelectedFile(null);
      setUploadError("");

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

      await queryClient.invalidateQueries({
        queryKey: ["knowledge-documents"],
      });
    },
    onError: (err) => {
      setUploadError(
        err.response?.data?.detail ||
          err.message ||
          "Document upload failed."
      );
    },
  });

  const documents = data?.items || [];
  const total = data?.total || 0;

  const indexedCount = documents.filter(
    (doc) => doc.status === "indexed"
  ).length;

const processingCount =
  documents.filter((doc) => doc.status === "processing").length +
  (uploadMutation.isPending ? 1 : 0);

  const failedCount = documents.filter(
    (doc) => doc.status === "failed"
  ).length;

  function handleFileSelection(event) {
    const file = event.target.files?.[0];

    setUploadError("");

    if (!file) return;

    const extension = file.name.split(".").pop().toLowerCase();

    if (!["pdf", "docx"].includes(extension)) {
      setUploadError("Only PDF and DOCX files are supported.");
      event.target.value = "";
      return;
    }

    if (file.size === 0) {
      setUploadError("The selected file is empty.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setUploadError("Maximum allowed file size is 10 MB.");
      event.target.value = "";
      return;
    }

    setSelectedFile(file);
  }

  function handleUpload() {
    if (!selectedFile || uploadMutation.isPending) return;

    setUploadError("");
    uploadMutation.mutate(selectedFile);
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-indigo-600">
            Knowledge Management
          </p>
          <h1 className="mt-1 text-3xl font-bold tracking-tight text-slate-900">
            Knowledge Base
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Upload trusted documents to power your AI knowledge assistant.
          </p>
        </div>

        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
        >
          <RefreshCw
            size={16}
            className={isFetching ? "animate-spin" : ""}
          />
          Refresh
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "Total Documents", value: total, icon: Files },
          { label: "Indexed", value: indexedCount, icon: CheckCircle2 },
          { label: "Processing", value: processingCount, icon: Clock },
          { label: "Failed", value: failedCount, icon: AlertCircle },
        ].map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-200 bg-white p-5"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium text-slate-500">
                {label}
              </p>
              <Icon size={19} className="text-indigo-500" />
            </div>
            <p className="mt-3 text-3xl font-bold text-slate-900">
              {value}
            </p>
          </div>
        ))}
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="mb-5 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <FileUp size={22} />
          </div>
          <div>
            <h2 className="font-semibold text-slate-900">
              Upload Knowledge Document
            </h2>
            <p className="text-sm text-slate-500">
              PDF or DOCX, maximum 10 MB.
            </p>
          </div>
        </div>

        <div
          onClick={() => fileInputRef.current?.click()}
          className="cursor-pointer rounded-xl border-2 border-dashed border-slate-200 bg-slate-50 px-5 py-10 text-center transition hover:border-indigo-400 hover:bg-indigo-50/30"
        >
          <FileText size={34} className="mx-auto text-indigo-500" />
          <p className="mt-3 text-sm font-semibold text-slate-800">
            Click to select a document
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Supported formats: PDF, DOCX
          </p>

          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            className="hidden"
            onChange={handleFileSelection}
          />
        </div>

        {selectedFile && (
          <div className="mt-4 flex items-center justify-between rounded-xl border border-indigo-100 bg-indigo-50/50 p-4">
            <div className="flex min-w-0 items-center gap-3">
              <FileText className="shrink-0 text-indigo-600" size={22} />
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold text-slate-800">
                  {selectedFile.name}
                </p>
                <p className="text-xs text-slate-500">
                  {formatFileSize(selectedFile.size)}
                </p>
              </div>
            </div>

            <button
              onClick={() => {
                setSelectedFile(null);
                fileInputRef.current.value = "";
              }}
              disabled={uploadMutation.isPending}
              className="rounded-lg p-2 text-slate-500 hover:bg-white"
              aria-label="Remove selected file"
            >
              <X size={18} />
            </button>
          </div>
        )}

        {uploadError && (
          <div className="mt-4 flex items-start gap-2 rounded-xl bg-red-50 p-3 text-sm text-red-700">
            <AlertCircle size={17} className="mt-0.5 shrink-0" />
            {uploadError}
          </div>
        )}

        <button
          onClick={handleUpload}
          disabled={!selectedFile || uploadMutation.isPending}
          className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
        >
          {uploadMutation.isPending ? (
            <>
              <LoaderCircle size={17} className="animate-spin" />
              Extracting and indexing...
            </>
          ) : (
            <>
              <FileUp size={17} />
              Upload and Index
            </>
          )}
        </button>

        {uploadMutation.isPending && (
          <p className="mt-3 text-xs text-slate-500">
            This can take a few minutes while your document is extracted,
            chunked, embedded, and indexed.
          </p>
        )}
      </section>

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-100 p-6">
          <div>
            <h2 className="font-semibold text-slate-900">
              Knowledge Documents
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Your uploaded and indexed knowledge sources.
            </p>
          </div>
          <Database size={21} className="text-indigo-500" />
        </div>

        {isLoading ? (
          <div className="flex items-center justify-center gap-2 p-12 text-sm text-slate-500">
            <LoaderCircle size={18} className="animate-spin" />
            Loading documents...
          </div>
        ) : isError ? (
          <div className="p-8 text-center">
            <AlertCircle className="mx-auto text-red-500" size={28} />
            <p className="mt-3 text-sm font-medium text-slate-800">
              Unable to load knowledge documents.
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {error?.response?.data?.detail || error.message}
            </p>
            <button
              onClick={() => refetch()}
              className="mt-4 text-sm font-semibold text-indigo-600"
            >
              Try again
            </button>
          </div>
        ) : documents.length === 0 ? (
          <div className="p-12 text-center">
            <Files size={34} className="mx-auto text-slate-300" />
            <p className="mt-3 font-semibold text-slate-800">
              No knowledge documents yet
            </p>
            <p className="mt-1 text-sm text-slate-500">
              Upload your first PDF or DOCX to get started.
            </p>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {documents.map((doc) => (
              <div
                key={doc.id}
                className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center"
              >
                <div className="flex min-w-0 items-start gap-3">
                  <div className="rounded-xl bg-slate-100 p-3 text-slate-600">
                    <FileText size={21} />
                  </div>

                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-slate-900">
                      {doc.original_filename}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {formatFileSize(doc.file_size)} · {doc.chunk_count} chunks
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      Uploaded {formatDate(doc.created_at)}
                    </p>

                    {doc.embedding_model && (
                      <p className="mt-1 text-xs text-slate-400">
                        Model: {doc.embedding_model}
                      </p>
                    )}

                    {doc.error_message && (
                      <p className="mt-2 break-words text-xs text-red-600">
                        {doc.error_message}
                      </p>
                    )}
                  </div>
                </div>

                <div className="shrink-0">
                  <StatusBadge status={doc.status} />
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
