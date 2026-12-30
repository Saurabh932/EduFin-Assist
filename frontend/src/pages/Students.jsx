import { useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  ArrowUpRight,
  Copy,
  Search,
  Users,
  X,
} from "lucide-react";

import { studentService } from "../services/studentService";
import { TableSkeleton } from "../components/ui/Skeleton";
import EmptyState from "../components/ui/EmptyState";
import { useToast } from "../components/ui/ToastProvider";

function isProfileReady(student) {
  return Boolean(
    student.nationality &&
      student.country_of_residence &&
      student.residency_verification_status === "verified"
  );
}

function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export default function Students() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [selectedStudent, setSelectedStudent] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone: "",
    country: "",
    target_country: "",
  });
  const [formError, setFormError] = useState("");

  const { data: students = [], isLoading, isError } = useQuery({
    queryKey: ["students"],
    queryFn: studentService.getAll,
  });

  const createMutation = useMutation({
    mutationFn: studentService.create,
    onSuccess: (newStudent) => {
      queryClient.invalidateQueries({ queryKey: ["students"] });
      toast.success(
        `Added student ${newStudent.first_name} ${newStudent.last_name}`
      );
      setShowForm(false);
      setFormError("");
      setForm({
        first_name: "",
        last_name: "",
        email: "",
        phone: "",
        country: "",
        target_country: "",
      });
      navigate(`/students/${newStudent.id}`);
    },
    onError: (error) => {
      const msg = error.response?.data?.detail || "Could not create student.";
      setFormError(msg);
      toast.error(msg);
    },
  });

  const filteredStudents = useMemo(() => {
    const term = search.toLowerCase().trim();
    return students.filter((student) => {
      const ready = isProfileReady(student);
      if (statusFilter === "ready" && !ready) return false;
      if (statusFilter === "incomplete" && ready) return false;

      if (!term) return true;
      return [
        student.first_name,
        student.last_name,
        student.email,
        student.phone,
        student.target_country,
        student.country,
      ]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(term));
    });
  }, [students, search, statusFilter]);

  function handleChange(event) {
    setForm((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    setFormError("");

    createMutation.mutate({
      ...form,
      email: form.email.trim() || null,
      phone: form.phone.trim() || null,
      country: form.country.trim() || null,
      target_country: form.target_country.trim() || null,
    });
  }

  function copyValue(value, label) {
    if (!value) return;
    navigator.clipboard?.writeText(value);
    toast.success(`${label} copied.`);
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Students
        </h1>

        <button
          onClick={() => setShowForm(true)}
          className="rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
        >
          Add student
        </button>
      </div>

      {/* Reference-style flat directory table */}
      <div className="overflow-hidden rounded-2xl bg-white">
        <div className="flex flex-wrap items-center justify-between gap-3 px-6 py-4">
          <div className="relative w-full sm:max-w-xs">
            <Search
              size={15}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search students..."
              className="w-full rounded-xl bg-slate-50 py-2 pl-9 pr-3 text-sm outline-none"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(event) => setStatusFilter(event.target.value)}
            aria-label="Filter by profile status"
            className="rounded-xl bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 outline-none"
          >
            <option value="all">Status: All ({students.length})</option>
            <option value="ready">Ready</option>
            <option value="incomplete">Incomplete</option>
          </select>
        </div>

        {isLoading ? (
          <TableSkeleton rows={8} cols={5} />
        ) : isError ? (
          <p className="p-8 text-sm text-red-600">
            Unable to retrieve students.
          </p>
        ) : filteredStudents.length === 0 ? (
          <div className="p-6">
            <EmptyState
              icon={Users}
              title={search ? "No matching students" : "No students registered"}
              description={
                search
                  ? "Try a different search term or status filter."
                  : "Add a student to start managing their profile."
              }
            />
          </div>
        ) : (
          <div className="overflow-x-auto px-4 pb-4">
            <table className="w-full min-w-[740px] border-separate border-spacing-y-1 text-left">
              <thead>
                <tr className="text-[11px] font-medium text-slate-400">
                  <th className="w-12 py-3 pl-4 pr-2">
                    <span className="sr-only">Select</span>
                  </th>
                  <th className="w-[17%] px-4 py-3">Created on</th>
                  <th className="w-[33%] px-4 py-3">Student</th>
                  <th className="w-[16%] px-4 py-3">Target</th>
                  <th className="w-[15%] px-4 py-3">Status</th>
                  <th className="px-4 py-3 pr-5">Origin</th>
                </tr>
              </thead>

              <tbody>
                {filteredStudents.map((student, index) => {
                  const ready = isProfileReady(student);
                  const reverseIndex = filteredStudents.length - 1 - index;
                  return (
                    <tr
                      key={student.id}
                      onClick={() => setSelectedStudent(student)}
                      style={{
                        animationDelay: `${reverseIndex * 40}ms`,
                      }}
                      className="row-float cursor-pointer transition-colors hover:bg-slate-50"
                    >
                      <td className="rounded-l-xl py-3.5 pl-4 pr-2">
                        <span className="block h-3.5 w-3.5 rounded bg-slate-100" />
                      </td>
                      <td className="px-4 py-3.5 text-xs font-medium tabular-nums text-slate-600">
                        {formatDate(student.created_at)}
                      </td>
                      <td className="px-4 py-3.5">
                        <div className="flex items-center gap-3.5">
                          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-100 text-[11px] font-semibold text-slate-700">
                            {student.first_name?.[0]}
                            {student.last_name?.[0]}
                          </span>
                          <span className="text-sm font-medium text-slate-800">
                            {student.first_name} {student.last_name}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3.5 text-xs font-semibold text-slate-700">
                        {student.target_country || "—"}
                      </td>
                      <td className="px-4 py-3.5">
                        <span
                          className={`inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                            ready
                              ? "bg-emerald-50 text-emerald-700"
                              : "bg-red-50 text-red-700"
                          }`}
                        >
                          {ready ? "Ready" : "Incomplete"}
                        </span>
                      </td>
                      <td className="rounded-r-xl px-4 py-3.5 pr-5 text-xs font-medium text-slate-500">
                        {student.country || student.nationality || "—"}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Slide-over Details panel rendered in a portal so fixed inset-0 covers the full viewport */}
      {selectedStudent &&
        createPortal(
          <div
            className="drawer-backdrop-enter fixed inset-0 z-50 flex justify-end bg-black/30 backdrop-blur-sm"
            onClick={() => setSelectedStudent(null)}
          >
            <aside
              onClick={(e) => e.stopPropagation()}
              className="drawer-enter flex h-full w-full max-w-sm flex-col bg-white shadow-2xl"
            >
              <div className="flex items-center justify-between px-6 py-5">
                <h2 className="text-base font-semibold text-slate-900">
                  Details
                </h2>
                <button
                  type="button"
                  onClick={() => setSelectedStudent(null)}
                  aria-label="Close details"
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                >
                  <X size={18} />
                </button>
              </div>

              <div className="flex-1 space-y-5 overflow-y-auto px-6 pb-6">
                {/* Student summary header */}
                <div className="flex items-center justify-between gap-3 rounded-2xl bg-slate-50 p-4">
                  <div className="flex min-w-0 items-center gap-3">
                    <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-slate-200 text-xs font-bold text-slate-700">
                      {selectedStudent.first_name?.[0]}
                      {selectedStudent.last_name?.[0]}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-900">
                        {selectedStudent.first_name} {selectedStudent.last_name}
                      </p>
                      <p className="text-[11px] tabular-nums text-slate-400">
                        Added {formatDate(selectedStudent.created_at)}
                      </p>
                    </div>
                  </div>
                  <span
                    className={`shrink-0 inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                      isProfileReady(selectedStudent)
                        ? "bg-emerald-50 text-emerald-700"
                        : "bg-red-50 text-red-700"
                    }`}
                  >
                    {isProfileReady(selectedStudent) ? "Ready" : "Incomplete"}
                  </span>
                </div>

                {/* Basic copyable info */}
                <div className="space-y-3">
                  <CopyField
                    label="Student ID"
                    value={selectedStudent.id}
                    display={selectedStudent.id}
                    mono
                    onCopy={() => copyValue(selectedStudent.id, "Student ID")}
                  />
                  <CopyField
                    label="Profile link"
                    value={`${window.location.origin}/students/${selectedStudent.id}`}
                    display={`/students/${selectedStudent.id.slice(0, 12)}...`}
                    mono
                    onCopy={() =>
                      copyValue(
                        `${window.location.origin}/students/${selectedStudent.id}`,
                        "Profile link"
                      )
                    }
                  />
                  <CopyField
                    label="Email"
                    value={selectedStudent.email}
                    display={selectedStudent.email || "Not provided"}
                    onCopy={() => copyValue(selectedStudent.email, "Email")}
                  />
                  <CopyField
                    label="Contact"
                    value={selectedStudent.phone}
                    display={selectedStudent.phone || "Not provided"}
                    onCopy={() => copyValue(selectedStudent.phone, "Contact")}
                  />
                </div>

                {/* Compact location info */}
                <div className="space-y-2 rounded-2xl bg-slate-50 p-4 text-xs">
                  <InfoRow
                    label="Target country"
                    value={selectedStudent.target_country || "Not set"}
                  />
                  <InfoRow
                    label="Current country"
                    value={selectedStudent.country || "Not set"}
                  />
                  <InfoRow
                    label="Nationality"
                    value={selectedStudent.nationality || "Not set"}
                  />
                </div>
              </div>

              {/* Pinned bottom action */}
              <div className="px-6 py-4">
                <button
                  type="button"
                  onClick={() => navigate(`/students/${selectedStudent.id}`)}
                  className="inline-flex w-full items-center justify-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"
                >
                  View profile
                  <ArrowUpRight size={15} />
                </button>
              </div>
            </aside>
          </div>,
          document.body
        )}

      {/* Create student modal */}
      {showForm &&
        createPortal(
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/35 p-4 backdrop-blur-sm">
            <div className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl bg-white shadow-xl">
              <div className="flex items-center justify-between p-6">
                <h2 className="text-lg font-semibold text-slate-900">
                  Add new student
                </h2>
                <button
                  onClick={() => setShowForm(false)}
                  className="rounded-lg p-2 text-slate-400 hover:bg-slate-100"
                >
                  <X size={20} />
                </button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-5 px-6 pb-6">
                <div className="grid gap-4 sm:grid-cols-2">
                  {[
                    ["first_name", "First name", true],
                    ["last_name", "Last name", true],
                    ["email", "Email address", false],
                    ["phone", "Phone number", false],
                    ["country", "Current country", false],
                    ["target_country", "Target country", false],
                  ].map(([name, label, required]) => (
                    <div key={name}>
                      <label className="mb-2 block text-xs font-medium text-slate-600">
                        {label}
                        {required && <span className="text-red-500"> *</span>}
                      </label>
                      <input
                        name={name}
                        type={name === "email" ? "email" : "text"}
                        required={required}
                        value={form[name]}
                        onChange={handleChange}
                        className="w-full rounded-xl px-3 py-2.5 text-sm outline-none"
                      />
                    </div>
                  ))}
                </div>

                {formError && (
                  <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                    {formError}
                  </p>
                )}

                <div className="flex justify-end gap-3 pt-2">
                  <button
                    type="button"
                    onClick={() => setShowForm(false)}
                    className="rounded-xl bg-slate-100 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-200"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={createMutation.isPending}
                    className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-700"
                  >
                    {createMutation.isPending ? "Creating..." : "Create student"}
                  </button>
                </div>
              </form>
            </div>
          </div>,
          document.body
        )}
    </div>
  );
}

function CopyField({ label, value, display, mono, onCopy }) {
  return (
    <div>
      <p className="mb-1 text-[11px] font-medium text-slate-500">{label}</p>
      <div className="flex items-center justify-between gap-2 rounded-xl bg-slate-50 px-3 py-2.5">
        <span
          className={`truncate text-xs ${
            value ? "text-slate-800" : "text-slate-400"
          } ${mono ? "font-mono" : "font-medium"}`}
        >
          {display}
        </span>
        {value && (
          <button
            type="button"
            onClick={onCopy}
            aria-label={`Copy ${label.toLowerCase()}`}
            className="shrink-0 rounded-lg p-1 text-slate-400 hover:bg-slate-200 hover:text-slate-700"
          >
            <Copy size={14} />
          </button>
        )}
      </div>
    </div>
  );
}

function InfoRow({ label, value }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-slate-500">{label}</span>
      <span className="truncate font-medium text-slate-800">{value}</span>
    </div>
  );
}
