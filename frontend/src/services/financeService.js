import api from "../lib/api";

export const financeService = {
  getLenders: async (params = {}) => {
    const response = await api.get("/lenders", { params });
    return response.data;
  },

  getLoanProducts: async (params = {}) => {
    const response = await api.get("/loan-products", { params });
    return response.data;
  },

  getStudentLoanComparisons: async (studentId, params = {}) => {
    const response = await api.get(`/students/${studentId}/loan-comparisons`, {
      params,
    });
    return response.data;
  },

  estimateLoan: async (payload) => {
    const response = await api.post("/loans/estimate", payload);
    return response.data;
  },

  analyzeLenderPolicies: async (studentId, params = {}) => {
    const response = await api.post(
      `/students/${studentId}/loan-policy-analysis`,
      null,
      { params }
    );
    return response.data;
  },
};
