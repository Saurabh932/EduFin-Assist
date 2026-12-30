import api from "../lib/api";

export const assessmentService = {
  list: async (studentId) => {
    const params = studentId ? { student_id: studentId } : {};
    const response = await api.get("/assessments", { params });
    return response.data;
  },

  getById: async (assessmentId) => {
    const response = await api.get(`/assessments/${assessmentId}`);
    return response.data;
  },

  run: async (payload) => {
    const response = await api.post("/assessments", payload, {
      timeout: 120000,
    });
    return response.data;
  },

  review: async (assessmentId, payload) => {
    const response = await api.post(
      `/assessments/${assessmentId}/review`,
      payload
    );
    return response.data;
  },
};
