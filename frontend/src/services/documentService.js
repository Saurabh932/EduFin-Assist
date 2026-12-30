import api from "../lib/api";

export const documentService = {
  getByStudent: async (studentId) => {
    const response = await api.get(
      `/students/${studentId}/documents`
    );
    return response.data;
  },

  getById: async (documentId) => {
    const response = await api.get(`/documents/${documentId}`);
    return response.data;
  },

  upload: async (studentId, file) => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post(
      `/students/${studentId}/documents`,
      formData
    );

    return response.data;
  },

  process: async (documentId) => {
    const response = await api.post(
      `/documents/${documentId}/process`
    );
    return response.data;
  },

  extract: async (documentId) =>
  (
    await api.post(
      `/documents/${documentId}/extract`,
      {},
      { timeout: 300000 }
    )
  ).data,

  getExtraction: async (documentId) => {
    const response = await api.get(
      `/documents/${documentId}/ai-extraction`
    );
    return response.data;
  },

  review: async (documentId, reviewData) => {
    const response = await api.post(
      `/documents/${documentId}/review`,
      reviewData
    );
    return response.data;
  },

  applyExtraction: async (documentId, payload) => {
    const response = await api.post(
      `/documents/${documentId}/apply-extraction`,
      payload
    );
    return response.data;
  },

  delete: async (documentId) => {
    await api.delete(`/documents/${documentId}`);
  },
};