import { Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import Students from "./pages/Students";
import StudentDetails from "./pages/StudentDetails";
import KnowledgeBase from "./pages/KnowledgeBase";
import KnowledgeAssistant from "./pages/KnowledgeAssistant";
import Universities from "./pages/Universities";
import UniversityDetails from "./pages/UniversityDetails";
import ProgrammeDetails from "./pages/ProgrammeDetails";
import StudentMatches from "./pages/StudentMatches";

import Scholarships from "./pages/Scholarships";
import ScholarshipDetails from "./pages/ScholarshipDetails";
import StudentScholarshipMatches from "./pages/StudentScholarshipMatches";
import LoanProducts from "./pages/LoanProducts";
import StudentLoanComparison from "./pages/StudentLoanComparison";
import Assessments from "./pages/Assessments";

export default function App() {
  return (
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
        <Route path="/loan-comparison" element={<StudentLoanComparison />} />
        <Route path="/assessments" element={<Assessments />} />

        <Route path="/knowledge" element={<KnowledgeBase />} />
        <Route
          path="/knowledge/assistant"
          element={<KnowledgeAssistant />}
        />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}