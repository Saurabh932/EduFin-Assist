import api from "../lib/api";

export const scholarshipService = {
  getScholarships: async (params = {}) => {
    const response = await api.get("/scholarships", { params });
    return response.data;
  },

  getScholarship: async (scholarshipId) => {
    const response = await api.get(`/scholarships/${scholarshipId}`);
    return response.data;
  },

  getRequirementGroups: async (scholarshipId) => {
    const response = await api.get(
      `/scholarships/${scholarshipId}/requirement-groups`
    );
    return response.data;
  },

  getRequirements: async (groupId) => {
    const response = await api.get(
      `/scholarship-requirement-groups/${groupId}/requirements`
    );
    return response.data;
  },

  getStudentScholarshipMatches: async (studentId) => {
    const response = await api.get(
      `/students/${studentId}/scholarship-matches`
    );
    return response.data;
  },

  getStudentScholarshipEligibility: async (studentId, scholarshipId) => {
    const response = await api.get(
      `/students/${studentId}/scholarships/${scholarshipId}/eligibility`
    );
    return response.data;
  },
};