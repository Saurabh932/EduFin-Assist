
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useMutation, useQuery } from "@tanstack/react-query";
import {
  Bot,
  User,
  Send,
  Sparkles,
  FileText,
  LoaderCircle,
  AlertCircle,
  BookOpen,
  RotateCcw,
} from "lucide-react";

import knowledgeService from "../services/knowledgeService";

export default function KnowledgeAssistant() {
  const [question, setQuestion] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [messages, setMessages] = useState([]);

  const { data } = useQuery({
    queryKey: ["knowledge-documents"],
    queryFn: () => knowledgeService.getDocuments(),
  });

  const indexedDocuments = (data?.items || []).filter(
    (doc) => doc.status === "indexed"
  );

  const queryMutation = useMutation({
    mutationFn: knowledgeService.askQuestion,
    onSuccess: (response, variables) => {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          response,
        },
      ]);
    },
    onError: (error, variables) => {
      setMessages((previous) => [
        ...previous,
        {
          role: "error",
          question: variables.question,
          message:
            error.response?.data?.detail ||
            error.message ||
            "Unable to generate an answer.",
        },
      ]);
    },
  });

  function handleSubmit(event) {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || queryMutation.isPending) return;

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: trimmedQuestion,
      },
    ]);

    queryMutation.mutate({
      question: trimmedQuestion,
      documentId: documentId || null,
      topK: 5,
    });

    setQuestion("");
  }

  function handleReset() {
    if (queryMutation.isPending) return;
    setMessages([]);
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-indigo-600">
            AI Workspace
          </p>
          <h1 className="mt-1 text-3xl font-bold tracking-tight text-slate-900">
            Knowledge Assistant
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Ask questions and get answers grounded in your uploaded documents.
          </p>
        </div>

        <button
          onClick={handleReset}
          disabled={messages.length === 0 || queryMutation.isPending}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50 disabled:opacity-50"
        >
          <RotateCcw size={16} />
          New conversation
        </button>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5">
        <label className="mb-2 block text-sm font-semibold text-slate-800">
          Knowledge source
        </label>

        <select
          value={documentId}
          onChange={(event) => setDocumentId(event.target.value)}
          className="w-full rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700 outline-none focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100"
        >
          <option value="">All indexed documents</option>
          {indexedDocuments.map((doc) => (
            <option key={doc.id} value={doc.id}>
              {doc.original_filename}
            </option>
          ))}
        </select>

        <p className="mt-2 text-xs text-slate-500">
          Select a specific document or search across all indexed documents.
        </p>
      </section>

      <section className="flex min-h-[520px] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center gap-3 border-b border-slate-100 p-5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white">
            <Bot size={22} />
          </div>
          <div>
            <h2 className="font-semibold text-slate-900">
              EduFin Knowledge AI
            </h2>
            <p className="text-xs text-emerald-600">
              Evidence-grounded assistant
            </p>
          </div>
        </div>

        <div className="flex-1 space-y-6 bg-slate-50/60 p-5 sm:p-7">
          {messages.length === 0 ? (
            <div className="flex min-h-[390px] flex-col items-center justify-center text-center">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-indigo-100 text-indigo-600">
                <Sparkles size={30} />
              </div>

              <h3 className="mt-5 text-lg font-bold text-slate-900">
                How can I help you today?
              </h3>

              <p className="mt-2 max-w-md text-sm text-slate-500">
                Ask about admission requirements, university policies,
                scholarships, tuition fees, or other information in your
                knowledge documents.
              </p>

              <div className="mt-6 grid w-full max-w-xl gap-3 sm:grid-cols-2">
                {[
                  "Summarize the knowledge documents.",
                  "What are the admission requirements?",
                  "What scholarships are available?",
                  "What is the annual tuition fee?",
                ].map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => setQuestion(suggestion)}
                    className="rounded-xl border border-slate-200 bg-white p-3 text-left text-sm text-slate-600 transition hover:border-indigo-300 hover:bg-indigo-50"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <div
                key={index}
                className={`flex gap-3 ${
                  message.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                {message.role !== "user" && (
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white">
                    <Bot size={19} />
                  </div>
                )}

                <div
                  className={`min-w-0 max-w-[90%] rounded-2xl p-4 sm:max-w-[85%] ${
                    message.role === "user"
                      ? "bg-indigo-600 text-white"
                      : message.role === "error"
                        ? "border border-red-200 bg-red-50 text-red-800"
                        : "border border-slate-200 bg-white text-slate-800"
                  }`}
                >
                  {message.role === "user" ? (
                    <div className="flex items-start gap-2">
                      <User size={17} className="mt-0.5 shrink-0" />
                      <p className="whitespace-pre-wrap text-sm leading-6">
                        {message.content}
                      </p>
                    </div>
                  ) : message.role === "error" ? (
                    <div className="flex items-start gap-2 text-sm">
                      <AlertCircle size={18} className="mt-0.5 shrink-0" />
                      <p>{message.message}</p>
                    </div>
                  ) : (
                    <div>
                      {message.response.insufficient_evidence && (
                        <div className="mb-3 flex items-center gap-2 rounded-lg bg-amber-50 p-3 text-xs font-semibold text-amber-800">
                          <AlertCircle size={16} />
                          Insufficient supporting evidence
                        </div>
                      )}

                      <div className="space-y-4 text-sm leading-7 text-slate-700">
                        <ReactMarkdown
                            remarkPlugins={[remarkGfm]}
                            components={{
                            h1: ({ children }) => (
                                <h1 className="text-xl font-bold text-slate-900">
                                {children}
                                </h1>
                            ),
                            h2: ({ children }) => (
                                <h2 className="text-lg font-bold text-slate-900">
                                {children}
                                </h2>
                            ),
                            h3: ({ children }) => (
                                <h3 className="text-base font-semibold text-slate-900">
                                {children}
                                </h3>
                            ),
                            p: ({ children }) => (
                                <p className="leading-7">{children}</p>
                            ),
                            ul: ({ children }) => (
                                <ul className="ml-5 list-disc space-y-1.5">
                                {children}
                                </ul>
                            ),
                            ol: ({ children }) => (
                                <ol className="ml-5 list-decimal space-y-1.5">
                                {children}
                                </ol>
                            ),
                            li: ({ children }) => (
                                <li className="pl-1">{children}</li>
                            ),
                            strong: ({ children }) => (
                                <strong className="font-semibold text-slate-900">
                                {children}
                                </strong>
                            ),
                            em: ({ children }) => (
                                <em className="italic">{children}</em>
                            ),
                            blockquote: ({ children }) => (
                                <blockquote className="border-l-4 border-indigo-300 pl-4 italic text-slate-600">
                                {children}
                                </blockquote>
                            ),
                            table: ({ children }) => (
                                <div className="overflow-x-auto rounded-xl border border-slate-200">
                                <table className="w-full border-collapse text-left text-sm">
                                    {children}
                                </table>
                                </div>
                            ),
                            thead: ({ children }) => (
                                <thead className="bg-slate-100">{children}</thead>
                            ),
                            th: ({ children }) => (
                                <th className="border-b border-slate-200 px-3 py-2 font-semibold text-slate-800">
                                {children}
                                </th>
                            ),
                            td: ({ children }) => (
                                <td className="border-b border-slate-100 px-3 py-2">
                                {children}
                                </td>
                            ),
                            code: ({ children }) => (
                                <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-xs text-indigo-700">
                                {children}
                                </code>
                            ),
                            hr: () => <hr className="border-slate-200" />,
                            }}
                        >
                            {message.response.answer}
                        </ReactMarkdown>
                        </div>

                      {message.response.citations?.length > 0 && (
                        <div className="mt-5 border-t border-slate-100 pt-4">
                          <div className="mb-3 flex items-center gap-2 text-xs font-bold uppercase tracking-wide text-slate-500">
                            <BookOpen size={15} />
                            Sources and citations
                          </div>

                          <div className="space-y-2">
                            {message.response.citations.map((citation) => (
                              <div
                                key={citation.chunk_id}
                                className="rounded-xl border border-slate-200 bg-slate-50 p-3"
                              >
                                <div className="flex items-start gap-2">
                                  <FileText
                                    size={17}
                                    className="mt-0.5 shrink-0 text-indigo-500"
                                  />
                                  <div className="min-w-0">
                                    <p className="break-words text-xs font-semibold text-slate-800">
                                      [{citation.source_id}] {citation.filename}
                                    </p>
                                    <div className="mt-1 flex flex-wrap gap-x-3 gap-y-1 text-xs text-slate-500">
                                      <span>
                                        Page: {citation.page_number ?? "N/A"}
                                      </span>
                                      <span>
                                        Relevance:{" "}
                                        {citation.relevance_score?.toFixed(4) ??
                                          "N/A"}
                                      </span>
                                    </div>
                                  </div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {message.role === "user" && (
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-slate-200 text-slate-600">
                    <User size={18} />
                  </div>
                )}
              </div>
            ))
          )}

          {queryMutation.isPending && (
            <div className="flex items-start gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600 text-white">
                <Bot size={19} />
              </div>
              <div className="rounded-2xl border border-slate-200 bg-white p-4">
                <div className="flex items-center gap-2 text-sm text-slate-500">
                  <LoaderCircle size={17} className="animate-spin" />
                  Searching documents and generating an answer...
                </div>
              </div>
            </div>
          )}
        </div>

        <form
          onSubmit={handleSubmit}
          className="border-t border-slate-100 bg-white p-4 sm:p-5"
        >
          <div className="flex items-end gap-3">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (
                  event.key === "Enter" &&
                  !event.shiftKey
                ) {
                  event.preventDefault();
                  handleSubmit(event);
                }
              }}
              rows={2}
              maxLength={2000}
              placeholder="Ask a question about your knowledge documents..."
              className="max-h-36 min-h-[52px] flex-1 resize-y rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm outline-none transition focus:border-indigo-400 focus:bg-white"
            />

            <button
              type="submit"
              disabled={!question.trim() || queryMutation.isPending}
              className="flex h-[52px] w-[52px] shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white transition hover:bg-indigo-700 disabled:opacity-50"
              aria-label="Send question"
            >
              {queryMutation.isPending ? (
                <LoaderCircle size={20} className="animate-spin" />
              ) : (
                <Send size={19} />
              )}
            </button>
          </div>

          <p className="mt-2 text-xs text-slate-400">
            AI-generated answers may contain errors. Verify important
            information against the cited source documents.
          </p>
        </form>
      </section>
    </div>
  );
}
