import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

export const api = axios.create({
  baseURL: API,
  headers: { "Content-Type": "application/json" },
  withCredentials: true,
});

// ---- Auth ----
export const exchangeSession = async (session_id) => {
  const { data } = await api.post(`/auth/session`, { session_id });
  return data;
};

export const fetchMe = async () => {
  const { data } = await api.get(`/auth/me`);
  return data;
};

export const logout = async () => {
  const { data } = await api.post(`/auth/logout`);
  return data;
};

export const fetchQuestions = async (survey_type) => {
  const { data } = await api.get(`/questions`, { params: { survey_type } });
  return data;
};

export const submitResponse = async (survey_type, answers) => {
  const { data } = await api.post(`/responses`, { survey_type, answers });
  return data;
};

export const fetchAnalytics = async () => {
  const { data } = await api.get(`/analytics`);
  return data;
};

export const fetchRecommendations = async () => {
  const { data } = await api.get(`/recommendations`);
  return data;
};

export const fetchResponses = async (survey_type) => {
  const params = survey_type ? { survey_type } : {};
  const { data } = await api.get(`/responses`, { params });
  return data;
};

export const deleteResponse = async (id) => {
  const { data } = await api.delete(`/responses/${id}`);
  return data;
};

export const createQuestion = async (payload) => {
  const { data } = await api.post(`/questions`, payload);
  return data;
};

export const updateQuestion = async (id, payload) => {
  const { data } = await api.put(`/questions/${id}`, payload);
  return data;
};

export const deleteQuestion = async (id) => {
  const { data } = await api.delete(`/questions/${id}`);
  return data;
};

export const reseedQuestions = async () => {
  const { data } = await api.post(`/questions/reseed`);
  return data;
};

export const exportCsvUrl = (survey_type) =>
  `${API}/responses/export?survey_type=${survey_type}`;
