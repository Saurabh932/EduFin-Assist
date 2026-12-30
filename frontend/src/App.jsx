import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";
import { ListSkeleton } from "./components/ui/Skeleton";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Students = lazy(() => import("./pages/Students"));
const StudentDetails = lazy(() => import("./pages/StudentDetails"));
const KnowledgeBase = lazy(() => import("./pages/KnowledgeBase"));
const KnowledgeAssistant = lazy(() => import("./pages/KnowledgeAssistant"));
const Universities = lazy(() => import("./pages/Universities"));
const UniversityDetails = lazy(() => import("./pages/UniversityDetails"));
const ProgrammeDetails = lazy(() => import("./pages/ProgrammeDetails"));
const StudentMatches = lazy(() => import("./pages/StudentMatches"));
const Scholarships = lazy(() => import("./pages/Scholarships"));
const ScholarshipDetails = lazy(() => import("./pages/ScholarshipDetails"));
const StudentScholarshipMatches = lazy(() =>
  import("./pages/StudentScholarshipMatches")
);
const LoanProducts = lazy(() => import("./pages/LoanProducts"));
const StudentLoanComparison = lazy(() =>
  import("./pages/StudentLoanComparison")
);
const Assessments = lazy(() => import("./pages/Assessments"));

function PageFallback() {
  return (
    <div className="py-2">
      <ListSkeleton count={3} />
    </div>
  );
}

export default function App() {
  return (
    <Suspense fallback={<PageFallback />}>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Dashboard />} />

          <Route path="/students" element={<Students />} />
          <Route path="/students/:studentId" element={<StudentDetails />} />

          <Route path="/universities" element={<Universities />} />
          <Route
            path="/universities/:universityId"
            element={<UniversityDetails />}
          />
          <Route
            path="/programmes/:programmeId"
            element={<ProgrammeDetails />}
          />
          <Route path="/matching" element={<StudentMatches />} />

          <Route path="/scholarships" element={<Scholarships />} />
          <Route
            path="/scholarships/:scholarshipId"
            element={<ScholarshipDetails />}
          />
          <Route
            path="/scholarship-matching"
            element={<StudentScholarshipMatches />}
          />

          <Route path="/loans" element={<LoanProducts />} />
          <Route
            path="/loan-comparison"
            element={<StudentLoanComparison />}
          />
          <Route path="/assessments" element={<Assessments />} />

          <Route path="/knowledge" element={<KnowledgeBase />} />
          <Route
            path="/knowledge/assistant"
            element={<KnowledgeAssistant />}
          />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
