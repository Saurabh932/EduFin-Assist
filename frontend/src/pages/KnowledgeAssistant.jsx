import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useMutation, useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  ArrowUp,
  BookOpen,
  ChevronDown,
  FileText,
  LoaderCircle,
  Mic,
  Plus,
} from "lucide-react";

import knowledgeService from "../services/knowledgeService";
import { useToast } from "../components/ui/ToastProvider";

const SUGGESTIONS = [
  "Summarize the knowledge documents.",
  "What are the admission requirements?",
  "What scholarships are available?",
  "What is the annual tuition fee?",
];

function extractErrorMessage(error) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((item) => item?.msg || "Invalid request.").join(" ");
  }
  return error?.message || "Unable to generate an answer.";
}

export default function KnowledgeAssistant() {
  const toast = useToast();
  const [question, setQuestion] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [messages, setMessages] = useState([]);
  const [slowGeneration, setSlowGeneration] = useState(false);

  const { data } = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
  });

  const indexedDocuments = (data?.items || []).filter(
    (doc) => doc.status === "indexed"
  );

  const queryMutation = useMutation({
    mutationFn: knowledgeService.askQuestion,
    onSuccess: (response) => {
      setSlowGeneration(false);
      setMessages((previous) => [
        ...previous,
        { role: "assistant", response },
      ]);
    },
    onError: (error, variables) => {
      setSlowGeneration(false);
      const message = extractErrorMessage(error);
      toast.error(message);
      setMessages((previous) => [
        ...previous,
        { role: "error", question: variables.question, message },
      ]);
    },
  });

  useEffect(() => {
    if (!queryMutation.isPending) return;
    const timer = window.setTimeout(() => setSlowGeneration(true), 3500);
    return () => window.clearTimeout(timer);
  }, [queryMutation.isPending]);

  function sendPrompt(rawText) {
    const trimmed = rawText.trim();
    if (!trimmed || queryMutation.isPending) return;

    setSlowGeneration(false);
    setMessages((previous) => [
      ...previous,
      { role: "user", content: trimmed },
    ]);

    queryMutation.mutate({
      question: trimmed,
      documentId: documentId || null,
      topK: 5,
    });

    setQuestion("");
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendPrompt(question);
  }

  function handleReset() {
    if (queryMutation.isPending || messages.length === 0) return;
    setMessages([]);
    toast.info("Started a new conversation.");
  }

  return (
    <div className="mx-auto flex h-[calc(100vh-8.5rem)] max-w-3xl flex-col overflow-hidden">
      <div className="flex shrink-0 items-center justify-between pb-4">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Assistant
        </h1>
        {messages.length > 0 && (
          <button
            type="button"
            onClick={handleReset}
            disabled={queryMutation.isPending}
            className="rounded-xl bg-white px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          >
            New chat
          </button>
        )}
      </div>

      <div className="flex-1 overflow-y-auto px-1 pb-6">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center text-center">
            <h2 className="text-2xl font-semibold tracking-tight text-slate-900">
              How can I help?
            </h2>

            <div className="mt-6 grid w-full max-w-xl gap-2.5 sm:grid-cols-2">
              {SUGGESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  onClick={() => sendPrompt(suggestion)}
                  className="rounded-xl bg-white px-4 py-3 text-left text-sm text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-5 pt-2">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${
                  message.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                {message.role === "user" ? (
                  <div className="max-w-[82%] rounded-full bg-zinc-900 px-5 py-2.5 text-sm leading-6 text-white shadow-sm">
                    {message.content}
                  </div>
                ) : message.role === "error" ? (
                  <div className="flex max-w-[85%] items-start gap-2 rounded-2xl bg-red-50 px-4 py-3 text-sm text-red-700">
                    <AlertCircle size={16} className="mt-0.5 shrink-0" />
                    <p>{String(message.message)}</p>
                  </div>
                ) : (
                  <div className="max-w-[88%] rounded-2xl bg-white px-5 py-4 text-sm leading-7 text-slate-800">
                    {message.response.insufficient_evidence && (
                      <div className="mb-3 flex items-center gap-2 rounded-lg bg-amber-50 px-3 py-2 text-xs font-medium text-amber-800">
                        <AlertCircle size={14} />
                        Insufficient supporting evidence
                      </div>
                    )}

                    <div className="space-y-3.5">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={{
                          h1: ({ children }) => (
                            <h1 className="pt-1 text-lg font-semibold text-slate-900">
                              {children}
                            </h1>
                          ),
                          h2: ({ children }) => (
                            <h2 className="pt-1 text-base font-semibold text-slate-900">
                              {children}
                            </h2>
                          ),
                          h3: ({ children }) => (
                            <h3 className="pt-1 text-sm font-semibold text-slate-900">
                              {children}
                            </h3>
                          ),
                          p: ({ children }) => (
                            <p className="leading-6 text-slate-700">{children}</p>
                          ),
                          ul: ({ children }) => (
                            <ul className="ml-5 list-disc space-y-1.5 text-slate-700">
                              {children}
                            </ul>
                          ),
                          ol: ({ children }) => (
                            <ol className="ml-5 list-decimal space-y-1.5 text-slate-700">
                              {children}
                            </ol>
                          ),
                          li: ({ children }) => (
                            <li className="pl-1 leading-6">{children}</li>
                          ),
                          strong: ({ children }) => (
                            <strong className="font-semibold text-slate-900">
                              {children}
                            </strong>
                          ),
                          blockquote: ({ children }) => (
                            <blockquote className="rounded-lg bg-slate-50 px-4 py-2 text-slate-600 italic">
                              {children}
                            </blockquote>
                          ),
                          table: ({ children }) => (
                            <div className="overflow-x-auto rounded-xl bg-slate-50">
                              <table className="w-full border-collapse text-left text-xs">
                                {children}
                              </table>
                            </div>
                          ),
                          thead: ({ children }) => (
                            <thead className="bg-slate-100/80">{children}</thead>
                          ),
                          th: ({ children }) => (
                            <th className="px-3.5 py-2.5 font-semibold text-slate-800">
                              {children}
                            </th>
                          ),
                          td: ({ children }) => (
                            <td className="px-3.5 py-2.5 text-slate-600">
                              {children}
                            </td>
                          ),
                          code: ({ children }) => (
                            <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-xs text-slate-800">
                              {children}
                            </code>
                          ),
                        }}
                      >
                        {message.response.answer}
                      </ReactMarkdown>
                    </div>

                    {message.response.citations?.length > 0 && (
                      <div className="mt-4 pt-3">
                        <div className="mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                          <BookOpen size={12} />
                          Sources
                        </div>
                        <div className="flex flex-wrap gap-2">
                          {message.response.citations.map((citation) => (
                            <div
                              key={citation.chunk_id}
                              className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-2.5 py-1 text-[11px] text-slate-600"
                            >
                              <FileText size={12} className="text-slate-400" />
                              <span className="max-w-[180px] truncate font-medium text-slate-700">
                                [{citation.source_id}] {citation.filename}
                              </span>
                              <span className="tabular-nums text-slate-400">
                                p.{citation.page_number ?? "—"}
                              </span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}

            {queryMutation.isPending && (
              <div className="flex justify-start">
                <div className="inline-flex items-center gap-2.5 rounded-2xl bg-white px-4 py-3 text-xs text-slate-600">
                  <LoaderCircle size={14} className="animate-spin text-slate-500" />
                  <span>
                    {slowGeneration
                      ? "Model is loading or generating response, please wait..."
                      : "Searching indexed documents..."}
                  </span>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Reference-style pill composer: [+] [Ask anything] [Mic] [↑] */}
      <div className="shrink-0 pt-2">
        <form onSubmit={handleSubmit}>
          <div className="flex items-center gap-2 rounded-full bg-white p-1.5 shadow-sm">
            <button
              type="button"
              onClick={handleReset}
              title="New conversation"
              aria-label="New conversation"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200"
            >
              <Plus size={17} />
            </button>

            <input
              type="text"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              maxLength={2000}
              placeholder="Ask anything"
              className="composer-input min-w-0 flex-1 bg-transparent px-1.5 py-2 text-sm text-slate-900 outline-none placeholder:text-slate-400"
            />

            <button
              type="button"
              disabled
              title="Voice input coming soon"
              aria-label="Voice input coming soon"
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-slate-100 text-slate-500"
            >
              <Mic size={16} />
            </button>

            <button
              type="submit"
              disabled={!question.trim() || queryMutation.isPending}
              aria-label="Send message"
              style={{ opacity: 1 }}
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-zinc-900 text-white hover:bg-zinc-800"
            >
              {queryMutation.isPending ? (
                <LoaderCircle size={16} className="animate-spin" />
              ) : (
                <ArrowUp size={17} />
              )}
            </button>
          </div>
        </form>

        <div className="mt-2.5 flex items-center justify-between px-2">
          <p className="text-[11px] text-slate-400">
            Verify answers against cited documents.
          </p>

          <div className="relative inline-flex items-center">
            <select
              value={documentId}
              onChange={(event) => setDocumentId(event.target.value)}
              aria-label="Select knowledge source"
              className="composer-select appearance-none rounded-full bg-white py-1.5 pl-3.5 pr-8 text-xs font-medium text-slate-600 shadow-sm outline-none hover:text-slate-900"
            >
              <option value="">All documents</option>
              {indexedDocuments.map((doc) => (
                <option key={doc.id} value={doc.id}>
                  {doc.original_filename}
                </option>
              ))}
            </select>
            <ChevronDown
              size={13}
              className="pointer-events-none absolute right-2.5 text-slate-400"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
