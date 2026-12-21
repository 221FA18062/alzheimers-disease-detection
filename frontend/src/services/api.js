import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:5001/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ── Request interceptor: attach JWT to every request ─────────────────────────
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ── Response interceptor: handle 401 globally ────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");
      // Only redirect if not already on auth pages
      if (
        !window.location.pathname.includes("/login") &&
        !window.location.pathname.includes("/register")
      ) {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

// ── Auth API ─────────────────────────────────────────────────────────────────

export const authAPI = {
  register: (data) => api.post("/auth/register", data),
  login: (data) => api.post("/auth/login", data),
  logout: () => api.post("/auth/logout"),
  me: () => api.get("/auth/me"),
};

// ── Predict API ──────────────────────────────────────────────────────────────

export const predictAPI = {
  /** Upload an MRI image for prediction. Accepts a File object. */
  predict: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return api.post("/predict", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },

  /** Get all predictions for the current user. */
  getHistory: () => api.get("/predictions"),
};

// ── Explain API ──────────────────────────────────────────────────────────────

export const explainAPI = {
  /** Get AI explanation for a prediction result. */
  explain: (predictionData) => api.post("/explain", predictionData),
};

export default api;
