import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

/**
 * Extracts a friendly error message from any axios error, falling back
 * gracefully if the backend is unreachable or returns an unexpected shape.
 */
export function getErrorMessage(error) {
  if (error?.response?.data?.message) {
    return error.response.data.message;
  }
  if (error?.code === "ECONNABORTED") {
    return "The request timed out. Please try again.";
  }
  if (error?.message === "Network Error") {
    return "Could not reach the server. Please make sure the backend is running.";
  }
  return "Something went wrong. Please try again.";
}

export async function uploadPaper(file, onUploadProgress) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/api/papers/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress,
  });
  return response.data;
}

export async function getPaper(paperId) {
  const response = await api.get(`/api/papers/${paperId}`);
  return response.data;
}

export async function listPapers() {
  const response = await api.get("/api/papers");
  return response.data;
}

export async function analyzeFeature(paperId, feature) {
  const response = await api.post(`/api/papers/${paperId}/analyze/${feature}`);
  return response.data;
}

export async function getAllAnalyses(paperId) {
  const response = await api.get(`/api/papers/${paperId}/analyses`);
  return response.data;
}

export async function deletePaper(paperId) {
  const response = await api.delete(`/api/papers/${paperId}`);
  return response.data;
}

export default api;
