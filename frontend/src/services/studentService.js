import api from "../lib/api";

export const studentService = {
  getAll: async () => {
    const response = await api.get("/students");
    return response.data;
  },

  getById: async (studentId) => {
    const response = await api.get(`/students/${studentId}`);
    return response.data;
  },

  create: async (studentData) => {
    const response = await api.post("/students", studentData);
    return response.data;
  },

  update: async (studentId, studentData) => {
    const response = await api.patch(
      `/students/${studentId}`,
      studentData
    );
    return response.data;
  },
};