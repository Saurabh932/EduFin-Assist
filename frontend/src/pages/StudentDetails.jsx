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
  Award,
  Pencil,
  Save,
  X,
  GraduationCap,
  Languages,
  Plus,
  ShieldCheck,
  Scale,
  GitBranch,
  Trash2,
} from "lucide-react";
import { useNavigate } from "react-router-dom";

import { studentService } from "../services/studentService";
import { documentService } from "../services/documentService";
import StatusBadge from "../components/ui/StatusBadge";
import { useToast } from "../components/ui/ToastProvider";
import Stepper from "../components/ui/Stepper";
import ProgressBar from "../components/ui/ProgressBar";
import ApplyExtractionModal from "../components/student/ApplyExtractionModal";

export default function StudentDetails() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const toast = useToast();

  const [selectedFile, setSelectedFile] = useState(null);
  const [actionError, setActionError] = useState("");
  const [activeExtraction, setActiveExtraction] = useState(null);
  const [applyModalExtraction, setApplyModalExtraction] = useState(null);
  const [applyError, setApplyError] = useState("");
  const [correctedData, setCorrectedData] = useState("");
  const [reviewerName, setReviewerName] = useState("Demo Counsellor");
  const [reviewComments, setReviewComments] = useState("");
  const [editingProfile, setEditingProfile] = useState(false);
  const [profileError, setProfileError] = useState("");
  const [profileForm, setProfileForm] = useState({
    nationality: "",
    country_of_residence: "",
    residency_verification_status: "unverified",
    financial_need_declared: "",
    financial_need_verification_status: "unverified",
  });
  const [showAcademicForm, setShowAcademicForm] = useState(false);
  const [academicError, setAcademicError] = useState("");
  const [academicForm, setAcademicForm] = useState({
    qualification: "Bachelor of Technology",
    institution_name: "",
    field_of_study: "Computer Science",
    grading_system: "CGPA",
    score: "",
    maximum_score: "10",
    graduation_year: "",
  });
  const [showLanguageForm, setShowLanguageForm] = useState(false);
  const [languageError, setLanguageError] = useState("");
  const [languageForm, setLanguageForm] = useState({
    test_type: "ielts",
    score_format: "ielts_band",
    overall_score: "",
    listening_score: "",
    reading_score: "",
    writing_score: "",
    speaking_score: "",
    test_date: "",
  });

  const studentQuery = useQuery({
    queryKey: ["student", studentId],
    queryFn: () => studentService.getById(studentId),
  });

  const documentsQuery = useQuery({
    queryKey: ["documents", studentId],
    queryFn: () => documentService.getByStudent(studentId),
  });

  const academicRecordsQuery = useQuery({
    queryKey: ["academicRecords", studentId],
    queryFn: () => studentService.getAcademicRecords(studentId),
  });

  const languageTestsQuery = useQuery({
    queryKey: ["languageTests", studentId],
    queryFn: () => studentService.getLanguageTests(studentId),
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
      toast.success("Document uploaded.");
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
    onSuccess: () => {
      toast.success("Document text extracted.");
      refreshDocuments();
    },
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
      setApplyModalExtraction(data);
      setApplyError("");
      setCorrectedData(JSON.stringify(data.extracted_data, null, 2));
      setActionError("");
      toast.success("AI extraction completed — confirm values to add to profile.");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "AI extraction failed."
      );
    },
  });

  const applyExtractionMutation = useMutation({
    mutationFn: ({ documentId, payload }) =>
      documentService.applyExtraction(documentId, payload),
    onSuccess: (data) => {
      setApplyModalExtraction(null);
      setApplyError("");
      toast.success(data.message || "Details applied to student profile.");
      queryClient.invalidateQueries({ queryKey: ["student", studentId] });
      queryClient.invalidateQueries({ queryKey: ["academic-records", studentId] });
      queryClient.invalidateQueries({ queryKey: ["language-tests", studentId] });
      refreshDocuments();
    },
    onError: (error) => {
      setApplyError(
        error.response?.data?.detail || "Could not apply extracted details."
      );
    },
  });

  const deleteDocumentMutation = useMutation({
    mutationFn: documentService.delete,
    onSuccess: (_, documentId) => {
      if (activeExtraction?.document_id === documentId) {
        setActiveExtraction(null);
      }
      if (applyModalExtraction?.document_id === documentId) {
        setApplyModalExtraction(null);
      }
      setActionError("");
      toast.success("Document deleted.");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "Could not delete document."
      );
    },
  });

  const reviewMutation = useMutation({
    mutationFn: ({ documentId, payload }) =>
      documentService.review(documentId, payload),
    onSuccess: () => {
      setActiveExtraction(null);
      setActionError("");
      toast.success("Document review submitted.");
      refreshDocuments();
    },
    onError: (error) => {
      setActionError(
        error.response?.data?.detail || "Review submission failed."
      );
    },
  });

  const updateProfileMutation = useMutation({
    mutationFn: (payload) => studentService.update(studentId, payload),
    onSuccess: () => {
      setEditingProfile(false);
      setProfileError("");
      toast.success("Eligibility profile updated.");
      queryClient.invalidateQueries({ queryKey: ["student", studentId] });
      queryClient.invalidateQueries({ queryKey: ["students"] });
      queryClient.invalidateQueries({ queryKey: ["scholarshipMatches"] });
    },
    onError: (error) => {
      setProfileError(
        error.response?.data?.detail || "Could not update eligibility profile."
      );
    },
  });

  const createAcademicMutation = useMutation({
    mutationFn: (payload) =>
      studentService.createAcademicRecord(studentId, payload),
    onSuccess: () => {
      setShowAcademicForm(false);
      setAcademicError("");
      toast.success("Academic record added.");
      setAcademicForm({
        qualification: "Bachelor of Technology",
        institution_name: "",
        field_of_study: "Computer Science",
        grading_system: "CGPA",
        score: "",
        maximum_score: "10",
        graduation_year: "",
      });
      queryClient.invalidateQueries({ queryKey: ["academicRecords", studentId] });
      queryClient.invalidateQueries({ queryKey: ["scholarshipMatches"] });
      queryClient.invalidateQueries({ queryKey: ["matches"] });
    },
    onError: (error) => {
      const detail = error.response?.data?.detail;
      setAcademicError(
        Array.isArray(detail)
          ? detail[0]?.msg || "Invalid academic record."
          : detail || "Could not add academic record."
      );
    },
  });

  const verifyAcademicMutation = useMutation({
    mutationFn: ({ recordId, status }) =>
      studentService.updateAcademicRecord(studentId, recordId, {
        verification_status: status,
        verified_by: status === "verified" ? reviewerName : null,
      }),
    onSuccess: (_data, vars) => {
      toast.success(
        vars.status === "verified"
          ? "Academic record marked verified."
          : "Academic record marked unverified."
      );
      queryClient.invalidateQueries({ queryKey: ["academicRecords", studentId] });
      queryClient.invalidateQueries({ queryKey: ["scholarshipMatches"] });
      queryClient.invalidateQueries({ queryKey: ["matches"] });
    },
  });

  const createLanguageMutation = useMutation({
    mutationFn: (payload) =>
      studentService.createLanguageTest(studentId, payload),
    onSuccess: () => {
      setShowLanguageForm(false);
      setLanguageError("");
      toast.success("Language test added.");
      setLanguageForm({
        test_type: "ielts",
        score_format: "ielts_band",
        overall_score: "",
        listening_score: "",
        reading_score: "",
        writing_score: "",
        speaking_score: "",
        test_date: "",
      });
      queryClient.invalidateQueries({ queryKey: ["languageTests", studentId] });
      queryClient.invalidateQueries({ queryKey: ["matches"] });
    },
    onError: (error) => {
      const detail = error.response?.data?.detail;
      setLanguageError(
        Array.isArray(detail)
          ? detail[0]?.msg || "Invalid language test."
          : detail || "Could not add language test."
      );
    },
  });

  const verifyLanguageMutation = useMutation({
    mutationFn: ({ testId, status }) =>
      studentService.updateLanguageTest(studentId, testId, {
        verification_status: status,
        verified_by: status === "verified" ? reviewerName : null,
      }),
    onSuccess: (_data, vars) => {
      toast.success(
        vars.status === "verified"
          ? "Language test marked verified."
          : "Language test marked unverified."
      );
      queryClient.invalidateQueries({ queryKey: ["languageTests", studentId] });
      queryClient.invalidateQueries({ queryKey: ["matches"] });
    },
  });

  const student = studentQuery.data;
  const documents = documentsQuery.data || [];
  const academicRecords = academicRecordsQuery.data || [];
  const languageTests = languageTestsQuery.data || [];

  function handleAddAcademicRecord(event) {
    event.preventDefault();
    setAcademicError("");
    createAcademicMutation.mutate({
      qualification: academicForm.qualification,
      institution_name: academicForm.institution_name,
      field_of_study: academicForm.field_of_study || null,
      grading_system: academicForm.grading_system,
      score: Number(academicForm.score),
      maximum_score: Number(academicForm.maximum_score),
      graduation_year: academicForm.graduation_year
        ? Number(academicForm.graduation_year)
        : null,
      is_current: false,
    });
  }

  function handleAddLanguageTest(event) {
    event.preventDefault();
    setLanguageError("");
    createLanguageMutation.mutate({
      test_type: languageForm.test_type,
      score_format: languageForm.score_format,
      overall_score: Number(languageForm.overall_score),
      listening_score: languageForm.listening_score
        ? Number(languageForm.listening_score)
        : null,
      reading_score: languageForm.reading_score
        ? Number(languageForm.reading_score)
        : null,
      writing_score: languageForm.writing_score
        ? Number(languageForm.writing_score)
        : null,
      speaking_score: languageForm.speaking_score
        ? Number(languageForm.speaking_score)
        : null,
      test_date: languageForm.test_date,
    });
  }

  function startEditingProfile() {
    if (!student) return;
    setProfileForm({
      nationality: student.nationality || "",
      country_of_residence: student.country_of_residence || "",
      residency_verification_status:
        student.residency_verification_status || "unverified",
      financial_need_declared:
        student.financial_need_declared === true
          ? "true"
          : student.financial_need_declared === false
          ? "false"
          : "",
      financial_need_verification_status:
        student.financial_need_verification_status || "unverified",
    });
    setProfileError("");
    setEditingProfile(true);
  }

  function handleSaveProfile(event) {
    event.preventDefault();
    setProfileError("");

    const payload = {
      nationality: profileForm.nationality.trim() || null,
      country_of_residence: profileForm.country_of_residence.trim() || null,
      residency_verification_status: profileForm.residency_verification_status,
      financial_need_declared:
        profileForm.financial_need_declared === "true"
          ? true
          : profileForm.financial_need_declared === "false"
          ? false
          : null,
      financial_need_verification_status:
        profileForm.financial_need_verification_status,
    };

    updateProfileMutation.mutate(payload);
  }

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

  const hasProfileDetails = Boolean(
    student.nationality && student.country_of_residence
  );
  const hasDocuments = documents.length > 0;
  const hasVerifiedRecords =
    academicRecords.some((r) => r.verification_status === "verified") ||
    languageTests.some((t) => t.verification_status === "verified");
  const studentSteps = [
    {
      label: "Profile",
      hint: hasProfileDetails ? "Details saved" : "Add nationality/residency",
      status: hasProfileDetails ? "completed" : "active",
    },
    {
      label: "Documents",
      hint: hasDocuments ? `${documents.length} uploaded` : "Upload PDF/DOCX",
      status: hasDocuments
        ? "completed"
        : hasProfileDetails
        ? "active"
        : "upcoming",
    },
    {
      label: "Verify Records",
      hint: hasVerifiedRecords ? "Verified" : "Mark records verified",
      status: hasVerifiedRecords
        ? "completed"
        : hasDocuments
        ? "active"
        : "upcoming",
    },
    {
      label: "Match & Assess",
      hint: "Run checks",
      status: hasVerifiedRecords ? "active" : "upcoming",
    },
  ];

  return (
    <div className="space-y-7">
      <button
        onClick={() => navigate("/students")}
        className="flex items-center gap-2 text-sm font-medium text-slate-500 hover:text-indigo-600"
      >
        <ArrowLeft size={17} />
        Back to students
      </button>

      <section className="space-y-4 rounded-2xl bg-white p-5">
        <ProgressBar
          label="Onboarding progress"
          value={
            (hasProfileDetails ? 1 : 0) +
            (hasDocuments ? 1 : 0) +
            (hasVerifiedRecords ? 1 : 0)
          }
          max={3}
        />
        <Stepper steps={studentSteps} />
      </section>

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

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={() =>
                navigate(`/matching?studentId=${studentId}`)
              }
              className="flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700"
            >
              <Target size={17} />
              Find matching programmes
            </button>

            <button
              onClick={() =>
                navigate(`/scholarship-matching?studentId=${studentId}`)
              }
              className="flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-5 py-3 text-sm font-semibold text-indigo-700 transition hover:bg-indigo-100"
            >
              <Award size={17} />
              Find scholarships
            </button>

            <button
              onClick={() =>
                navigate(`/loan-comparison?studentId=${studentId}`)
              }
              className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-slate-700 transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
            >
              <Scale size={17} />
              Compare loans
            </button>

            <button
              onClick={() =>
                navigate(`/assessments?studentId=${studentId}`)
              }
              className="flex items-center gap-2 rounded-xl border border-indigo-200 bg-white px-5 py-3 text-sm font-semibold text-indigo-700 transition hover:bg-indigo-50"
            >
              <GitBranch size={17} />
              Run assessment
            </button>
          </div>
        </div>

        <div className="mt-7 grid gap-5 border-t border-slate-100 pt-6 sm:grid-cols-3">
          <ProfileField label="Phone" value={student.phone} />
          <ProfileField label="Current country" value={student.country} />
          <ProfileField label="Target country" value={student.target_country} />
        </div>

        <div className="mt-6 border-t border-slate-100 pt-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-bold text-slate-900">
                Scholarship eligibility profile
              </h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Nationality, verified residency, and financial-need status kept
                distinct from current/target country.
              </p>
            </div>

            {!editingProfile && (
              <button
                type="button"
                onClick={startEditingProfile}
                className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
              >
                <Pencil size={13} />
                Edit eligibility profile
              </button>
            )}
          </div>

          {!editingProfile ? (
            <div className="mt-5 grid gap-5 sm:grid-cols-3">
              <ProfileField label="Nationality" value={student.nationality} />
              <VerifiedProfileField
                label="Country of residence"
                value={student.country_of_residence}
                status={student.residency_verification_status}
              />
              <VerifiedProfileField
                label="Financial need declared"
                value={
                  student.financial_need_declared === true
                    ? "Yes"
                    : student.financial_need_declared === false
                    ? "No"
                    : null
                }
                status={student.financial_need_verification_status}
              />
            </div>
          ) : (
            <form onSubmit={handleSaveProfile} className="mt-5 space-y-4">
              {profileError && (
                <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
                  {profileError}
                </div>
              )}

              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-700">
                    Nationality
                  </label>
                  <input
                    value={profileForm.nationality}
                    onChange={(event) =>
                      setProfileForm((prev) => ({
                        ...prev,
                        nationality: event.target.value,
                      }))
                    }
                    placeholder="e.g. India"
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-400"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-700">
                    Country of residence
                  </label>
                  <input
                    value={profileForm.country_of_residence}
                    onChange={(event) =>
                      setProfileForm((prev) => ({
                        ...prev,
                        country_of_residence: event.target.value,
                      }))
                    }
                    placeholder="e.g. India"
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-400"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-700">
                    Residency verification
                  </label>
                  <select
                    value={profileForm.residency_verification_status}
                    onChange={(event) =>
                      setProfileForm((prev) => ({
                        ...prev,
                        residency_verification_status: event.target.value,
                      }))
                    }
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm outline-none focus:border-indigo-400"
                  >
                    <option value="unverified">Unverified</option>
                    <option value="verified">Verified</option>
                  </select>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-700">
                    Financial need declared
                  </label>
                  <select
                    value={profileForm.financial_need_declared}
                    onChange={(event) =>
                      setProfileForm((prev) => ({
                        ...prev,
                        financial_need_declared: event.target.value,
                      }))
                    }
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm outline-none focus:border-indigo-400"
                  >
                    <option value="">Not declared</option>
                    <option value="true">Yes</option>
                    <option value="false">No</option>
                  </select>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-700">
                    Financial need verification
                  </label>
                  <select
                    value={profileForm.financial_need_verification_status}
                    onChange={(event) =>
                      setProfileForm((prev) => ({
                        ...prev,
                        financial_need_verification_status: event.target.value,
                      }))
                    }
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm outline-none focus:border-indigo-400"
                  >
                    <option value="unverified">Unverified</option>
                    <option value="verified">Verified</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setEditingProfile(false);
                    setProfileError("");
                  }}
                  className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
                >
                  <X size={14} />
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={updateProfileMutation.isPending}
                  className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-60"
                >
                  <Save size={14} />
                  {updateProfileMutation.isPending ? "Saving..." : "Save profile"}
                </button>
              </div>
            </form>
          )}
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
                <GraduationCap size={18} />
              </div>
              <div>
                <h2 className="text-sm font-bold text-slate-900">
                  Academic records
                </h2>
                <p className="text-xs text-slate-500">
                  Used for university & scholarship matching.
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => {
                setShowAcademicForm((open) => !open);
                setAcademicError("");
              }}
              className="flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
            >
              <Plus size={13} />
              Add record
            </button>
          </div>

          {showAcademicForm && (
            <form
              onSubmit={handleAddAcademicRecord}
              className="mt-4 space-y-3 rounded-xl border border-slate-200 bg-slate-50 p-4"
            >
              {academicError && (
                <p className="text-xs font-medium text-red-600">
                  {academicError}
                </p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <input
                  required
                  placeholder="Qualification (e.g. Bachelor of Technology)"
                  value={academicForm.qualification}
                  onChange={(e) =>
                    setAcademicForm((p) => ({ ...p, qualification: e.target.value }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  required
                  placeholder="Institution name"
                  value={academicForm.institution_name}
                  onChange={(e) =>
                    setAcademicForm((p) => ({
                      ...p,
                      institution_name: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  placeholder="Field of study (e.g. Computer Science)"
                  value={academicForm.field_of_study}
                  onChange={(e) =>
                    setAcademicForm((p) => ({
                      ...p,
                      field_of_study: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <select
                  value={academicForm.grading_system}
                  onChange={(e) => {
                    const grading = e.target.value;
                    const maxScore =
                      grading === "Percentage"
                        ? "100"
                        : grading === "GPA"
                        ? "4"
                        : "10";
                    setAcademicForm((p) => ({
                      ...p,
                      grading_system: grading,
                      maximum_score: maxScore,
                    }));
                  }}
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                >
                  <option value="CGPA">CGPA (out of 10)</option>
                  <option value="Percentage">Percentage (out of 100)</option>
                  <option value="GPA">GPA (out of 4)</option>
                </select>
                <input
                  required
                  type="number"
                  step="0.01"
                  placeholder="Score (e.g. 8.6)"
                  value={academicForm.score}
                  onChange={(e) =>
                    setAcademicForm((p) => ({ ...p, score: e.target.value }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  required
                  type="number"
                  step="0.01"
                  placeholder="Max score (e.g. 10)"
                  value={academicForm.maximum_score}
                  onChange={(e) =>
                    setAcademicForm((p) => ({
                      ...p,
                      maximum_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  type="number"
                  placeholder="Graduation year (optional)"
                  value={academicForm.graduation_year}
                  onChange={(e) =>
                    setAcademicForm((p) => ({
                      ...p,
                      graduation_year: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
              </div>
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowAcademicForm(false)}
                  className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-600"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createAcademicMutation.isPending}
                  className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  {createAcademicMutation.isPending ? "Saving..." : "Save record"}
                </button>
              </div>
            </form>
          )}

          <div className="mt-4 space-y-3">
            {academicRecords.length === 0 ? (
              <p className="text-xs text-slate-500">
                No academic records added yet.
              </p>
            ) : (
              academicRecords.map((rec) => {
                const verified = rec.verification_status === "verified";
                return (
                  <div
                    key={rec.id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-100 bg-slate-50 p-3"
                  >
                    <div>
                      <p className="text-xs font-semibold text-slate-800">
                        {rec.qualification}
                        {rec.field_of_study ? ` · ${rec.field_of_study}` : ""}
                      </p>
                      <p className="mt-0.5 text-[11px] text-slate-500">
                        {rec.institution_name} · {rec.score}/{rec.maximum_score}{" "}
                        {rec.grading_system}
                        {rec.graduation_year ? ` · ${rec.graduation_year}` : ""}
                      </p>
                    </div>
                    <button
                      type="button"
                      disabled={verifyAcademicMutation.isPending}
                      onClick={() =>
                        verifyAcademicMutation.mutate({
                          recordId: rec.id,
                          status: verified ? "unverified" : "verified",
                        })
                      }
                      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[11px] font-semibold transition ${
                        verified
                          ? "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200 hover:bg-emerald-100"
                          : "bg-amber-50 text-amber-700 ring-1 ring-amber-200 hover:bg-amber-100"
                      }`}
                    >
                      <ShieldCheck size={12} />
                      {verified ? "Verified" : "Mark verified"}
                    </button>
                  </div>
                );
              })
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="rounded-xl bg-indigo-50 p-2.5 text-indigo-600">
                <Languages size={18} />
              </div>
              <div>
                <h2 className="text-sm font-bold text-slate-900">
                  Language tests
                </h2>
                <p className="text-xs text-slate-500">
                  Used for university programme eligibility.
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => {
                setShowLanguageForm((open) => !open);
                setLanguageError("");
              }}
              className="flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700"
            >
              <Plus size={13} />
              Add test
            </button>
          </div>

          {showLanguageForm && (
            <form
              onSubmit={handleAddLanguageTest}
              className="mt-4 space-y-3 rounded-xl border border-slate-200 bg-slate-50 p-4"
            >
              {languageError && (
                <p className="text-xs font-medium text-red-600">
                  {languageError}
                </p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <select
                  value={languageForm.test_type}
                  onChange={(e) => {
                    const testType = e.target.value;
                    const defaultFormat =
                      testType === "ielts"
                        ? "ielts_band"
                        : testType === "pte"
                        ? "pte_gse"
                        : "toefl_2026";
                    setLanguageForm((p) => ({
                      ...p,
                      test_type: testType,
                      score_format: defaultFormat,
                    }));
                  }}
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                >
                  <option value="ielts">IELTS</option>
                  <option value="toefl">TOEFL</option>
                  <option value="pte">PTE</option>
                </select>
                <select
                  value={languageForm.score_format}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      score_format: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                >
                  <option value="ielts_band">IELTS Band (0-9)</option>
                  <option value="toefl_2026">TOEFL 2026 (1-6)</option>
                  <option value="toefl_legacy_120">TOEFL Legacy (0-120)</option>
                  <option value="pte_gse">PTE GSE (10-90)</option>
                </select>
                <input
                  required
                  type="number"
                  step="0.5"
                  placeholder="Overall score"
                  value={languageForm.overall_score}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      overall_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  required
                  type="date"
                  value={languageForm.test_date}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      test_date: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  type="number"
                  step="0.5"
                  placeholder="Listening (opt.)"
                  value={languageForm.listening_score}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      listening_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  type="number"
                  step="0.5"
                  placeholder="Reading (opt.)"
                  value={languageForm.reading_score}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      reading_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  type="number"
                  step="0.5"
                  placeholder="Writing (opt.)"
                  value={languageForm.writing_score}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      writing_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
                <input
                  type="number"
                  step="0.5"
                  placeholder="Speaking (opt.)"
                  value={languageForm.speaking_score}
                  onChange={(e) =>
                    setLanguageForm((p) => ({
                      ...p,
                      speaking_score: e.target.value,
                    }))
                  }
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-400"
                />
              </div>
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowLanguageForm(false)}
                  className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-600"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createLanguageMutation.isPending}
                  className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                >
                  {createLanguageMutation.isPending ? "Saving..." : "Save test"}
                </button>
              </div>
            </form>
          )}

          <div className="mt-4 space-y-3">
            {languageTests.length === 0 ? (
              <p className="text-xs text-slate-500">
                No language tests added yet.
              </p>
            ) : (
              languageTests.map((test) => {
                const verified = test.verification_status === "verified";
                return (
                  <div
                    key={test.id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-100 bg-slate-50 p-3"
                  >
                    <div>
                      <p className="text-xs font-semibold uppercase text-slate-800">
                        {test.test_type} · {test.overall_score}
                      </p>
                      <p className="mt-0.5 text-[11px] text-slate-500">
                        {test.score_format} · {test.test_date}
                      </p>
                    </div>
                    <button
                      type="button"
                      disabled={verifyLanguageMutation.isPending}
                      onClick={() =>
                        verifyLanguageMutation.mutate({
                          testId: test.id,
                          status: verified ? "unverified" : "verified",
                        })
                      }
                      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[11px] font-semibold transition ${
                        verified
                          ? "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200 hover:bg-emerald-100"
                          : "bg-amber-50 text-amber-700 ring-1 ring-amber-200 hover:bg-amber-100"
                      }`}
                    >
                      <ShieldCheck size={12} />
                      {verified ? "Verified" : "Mark verified"}
                    </button>
                  </div>
                );
              })
            )}
          </div>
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

                  <button
                    type="button"
                    onClick={() => {
                      if (
                        window.confirm(
                          `Delete "${document.original_filename}"? This removes the uploaded file and its extraction history.`
                        )
                      ) {
                        deleteDocumentMutation.mutate(document.id);
                      }
                    }}
                    disabled={
                      deleteDocumentMutation.isPending &&
                      deleteDocumentMutation.variables === document.id
                    }
                    title="Delete document"
                    className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 px-3 py-2 text-xs font-semibold text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                  >
                    <Trash2 size={14} />
                    Delete
                  </button>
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

            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => {
                  setApplyError("");
                  setApplyModalExtraction(activeExtraction);
                }}
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
              >
                <Sparkles size={14} />
                Apply to profile
              </button>
              <button
                onClick={() => setActiveExtraction(null)}
                className="text-sm font-medium text-slate-500 hover:text-slate-900"
              >
                Close
              </button>
            </div>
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
            <p className="mb-2.5 text-sm font-semibold text-slate-800">
              Extracted details
            </p>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {Object.entries(activeExtraction.extracted_data || {})
                .filter(
                  ([key, value]) =>
                    key !== "additional_information" &&
                    value !== null &&
                    value !== undefined &&
                    value !== ""
                )
                .map(([key, value]) => (
                  <div
                    key={key}
                    className="rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5"
                  >
                    <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                      {key.replaceAll("_", " ")}
                    </p>
                    <p className="mt-0.5 text-sm font-medium text-slate-900">
                      {typeof value === "boolean"
                        ? value
                          ? "Yes"
                          : "No"
                        : String(value)}
                    </p>
                  </div>
                ))}
            </div>

            <details className="mt-4 rounded-xl border border-slate-200 bg-slate-50/60 p-3">
              <summary className="cursor-pointer text-xs font-semibold text-slate-600 hover:text-slate-900">
                Advanced: View / edit raw JSON
              </summary>
              <textarea
                rows={10}
                value={correctedData}
                onChange={(event) => setCorrectedData(event.target.value)}
                className="mt-3 w-full rounded-xl border border-slate-200 bg-white p-3 font-mono text-xs leading-6 outline-none focus:border-indigo-400"
              />
            </details>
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

      {applyModalExtraction && (
        <ApplyExtractionModal
          key={applyModalExtraction.document_id}
          extraction={applyModalExtraction}
          isSubmitting={applyExtractionMutation.isPending}
          errorMessage={applyError}
          onClose={() => {
            setApplyModalExtraction(null);
            setApplyError("");
          }}
          onApply={(documentId, payload) =>
            applyExtractionMutation.mutate({ documentId, payload })
          }
        />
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

function VerifiedProfileField({ label, value, status }) {
  const isVerified = status === "verified";
  return (
    <div>
      <p className="text-xs text-slate-500">{label}</p>
      <div className="mt-1 flex flex-wrap items-center gap-2">
        <p className="text-sm font-semibold text-slate-800">
          {value || "Not provided"}
        </p>
        <span
          className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold ${
            isVerified
              ? "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200"
              : "bg-amber-50 text-amber-700 ring-1 ring-amber-200"
          }`}
        >
          {isVerified ? "Verified" : "Unverified"}
        </span>
      </div>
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