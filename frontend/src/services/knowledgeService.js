
import api from "../lib/api";

const knowledgeService = {
  async uploadDocument(file) {
    const formData = new FormData();
    formData.append("file", file);

    const response = await api.post(
      "/knowledge/documents",
      formData,
      {
        timeout: 300000,
      }
    );

    return response.data;
  },

  async getDocuments({ limit = 20, offset = 0 } = {}) {
    const response = await api.get("/knowledge/documents", {
      params: { limit, offset },
    });

    return response.data;
  },

  async getDocument(documentId) {
    const response = await api.get(
      `/knowledge/documents/${documentId}`
    );

    return response.data;
  },

  async askQuestion({ question, documentId = null, topK = 5 }) {
    const response = await api.post(
      "/knowledge/query",
      {
        question,
        document_id: documentId,
        top_k: topK,
      },
      {
        timeout: 300000,
      }
    );

    return response.data;
  },
};

export default knowledgeService;
