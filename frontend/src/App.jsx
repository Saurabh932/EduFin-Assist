
import { Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";
import Dashboard from "./pages/Dashboard";
import Students from "./pages/Students";
import StudentDetails from "./pages/StudentDetails";
import KnowledgeBase from "./pages/KnowledgeBase";
import KnowledgeAssistant from "./pages/KnowledgeAssistant";

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/students" element={<Students />} />
        <Route path="/students/:studentId" element={<StudentDetails />} />
        <Route path="/knowledge" element={<KnowledgeBase />} />
        <Route path="/knowledge/assistant" element={<KnowledgeAssistant />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
