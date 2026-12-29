
import api from "../lib/api";

export const universityService = {
  getUniversities: async (params = {}) => {
    const response = await api.get("/universities", { params });
    return response.data;
  },

  getUniversity: async (universityId) => {
    const response = await api.get(`/universities/${universityId}`);
    return response.data;
  },

  getProgrammes: async (universityId, params = {}) => {
    const response = await api.get(
      `/universities/${universityId}/programmes`,
      { params }
    );
    return response.data;
  },

  getProgramme: async (programmeId) => {
    const response = await api.get(`/programmes/${programmeId}`);
    return response.data;
  },

  getRequirementGroups: async (programmeId) => {
    const response = await api.get(
      `/programmes/${programmeId}/requirement-groups`
    );
    return response.data;
  },

  getRequirements: async (groupId) => {
    const response = await api.get(
      `/requirement-groups/${groupId}/requirements`
    );
    return response.data;
  },

  getStudentMatches: async (studentId, params = {}) => {
    const response = await api.get(
      `/students/${studentId}/programme-matches`,
      { params }
    );
    return response.data;
  },
};
