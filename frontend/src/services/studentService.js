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

  getAcademicRecords: async (studentId) => {
    const response = await api.get(`/students/${studentId}/academic-records`);
    return response.data;
  },

  createAcademicRecord: async (studentId, payload) => {
    const response = await api.post(
      `/students/${studentId}/academic-records`,
      payload
    );
    return response.data;
  },

  updateAcademicRecord: async (studentId, recordId, payload) => {
    const response = await api.patch(
      `/students/${studentId}/academic-records/${recordId}`,
      payload
    );
    return response.data;
  },

  getLanguageTests: async (studentId) => {
    const response = await api.get(`/students/${studentId}/language-tests`);
    return response.data;
  },

  createLanguageTest: async (studentId, payload) => {
    const response = await api.post(
      `/students/${studentId}/language-tests`,
      payload
    );
    return response.data;
  },

  updateLanguageTest: async (studentId, testId, payload) => {
    const response = await api.patch(
      `/students/${studentId}/language-tests/${testId}`,
      payload
    );
    return response.data;
  },
};