import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { Plus, Search, Users, X, ArrowUpRight } from "lucide-react";

import { studentService } from "../services/studentService";

export default function Students() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [search, setSearch] = useState("");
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
      setFormError(
        error.response?.data?.detail || "Could not create student."
      );
    },
  });

  const filteredStudents = useMemo(() => {
    const term = search.toLowerCase().trim();

    if (!term) return students;

    return students.filter((student) =>
      [
        student.first_name,
        student.last_name,
        student.email,
        student.phone,
        student.target_country,
      ]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(term))
    );
  }, [students, search]);

  function handleChange(event) {
    setForm((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    setFormError("");

    const payload = {
      ...form,
      email: form.email.trim() || null,
      phone: form.phone.trim() || null,
      country: form.country.trim() || null,
      target_country: form.target_country.trim() || null,
    };

    createMutation.mutate(payload);
  }

  return (
    <div className="space-y-7">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-indigo-600">Workspace</p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">
            Students
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            Manage student profiles and their application documents.
          </p>
        </div>

        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          <Plus size={18} />
          Add student
        </button>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 p-5">
          <div>
            <h2 className="font-bold text-slate-900">Student directory</h2>
            <p className="mt-1 text-xs text-slate-500">
              {students.length} registered students
            </p>
          </div>

          <div className="relative w-full sm:max-w-sm">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search by name, email or destination..."
              className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm outline-none focus:border-indigo-400"
            />
          </div>
        </div>

        {isLoading ? (
          <p className="p-8 text-sm text-slate-500">Loading students...</p>
        ) : isError ? (
          <p className="p-8 text-sm text-red-600">
            Unable to retrieve students.
          </p>
        ) : filteredStudents.length === 0 ? (
          <div className="p-14 text-center">
            <Users className="mx-auto text-slate-300" size={38} />
            <h3 className="mt-4 font-semibold text-slate-800">
              {search ? "No matching students" : "No students registered"}
            </h3>
            <p className="mt-2 text-sm text-slate-500">
              {search
                ? "Try a different search term."
                : "Add a student to start managing their profile."}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] text-left">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-6 py-4 font-semibold">Student</th>
                  <th className="px-6 py-4 font-semibold">Email</th>
                  <th className="px-6 py-4 font-semibold">Current country</th>
                  <th className="px-6 py-4 font-semibold">Target country</th>
                  <th className="px-6 py-4 text-right font-semibold">Action</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredStudents.map((student) => (
                  <tr
                    key={student.id}
                    className="transition hover:bg-slate-50"
                  >
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-50 text-sm font-bold text-indigo-700">
                          {student.first_name?.[0]}
                          {student.last_name?.[0]}
                        </div>
                        <span className="text-sm font-semibold text-slate-800">
                          {student.first_name} {student.last_name}
                        </span>
                      </div>
                    </td>

                    <td className="px-6 py-4 text-sm text-slate-600">
                      {student.email || "—"}
                    </td>

                    <td className="px-6 py-4 text-sm text-slate-600">
                      {student.country || "—"}
                    </td>

                    <td className="px-6 py-4 text-sm text-slate-600">
                      {student.target_country || "—"}
                    </td>

                    <td className="px-6 py-4 text-right">
                      <button
                        onClick={() => navigate(`/students/${student.id}`)}
                        className="inline-flex items-center gap-1 text-sm font-semibold text-indigo-600 hover:text-indigo-800"
                      >
                        View profile <ArrowUpRight size={15} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/40 p-4">
          <div className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl bg-white shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-100 p-6">
              <div>
                <h2 className="text-lg font-bold text-slate-900">
                  Add new student
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Enter the student's basic information.
                </p>
              </div>

              <button
                onClick={() => setShowForm(false)}
                className="rounded-lg p-2 text-slate-400 hover:bg-slate-100"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5 p-6">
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
                    <label className="mb-2 block text-sm font-medium text-slate-700">
                      {label}
                      {required && <span className="text-red-500"> *</span>}
                    </label>
                    <input
                      name={name}
                      type={name === "email" ? "email" : "text"}
                      required={required}
                      value={form[name]}
                      onChange={handleChange}
                      className="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm outline-none focus:border-indigo-400"
                    />
                  </div>
                ))}
              </div>

              {formError && (
                <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                  {formError}
                </p>
              )}

              <div className="flex justify-end gap-3 border-t border-slate-100 pt-5">
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={createMutation.isPending}
                  className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
                >
                  {createMutation.isPending ? "Creating..." : "Create student"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}