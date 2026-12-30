import axios from 'axios';

const API_BASE_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000/api/').replace(/\/?$/, '/');

const API = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

let refreshPromise = null;

function clearAuthAndRedirect() {
  localStorage.removeItem('tokens');
  localStorage.removeItem('user');
  if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
    window.location.href = '/login';
  }
}

// Request interceptor -> add Bearer token
API.interceptors.request.use(
  (config) => {
    const tokens = localStorage.getItem('tokens');

    if (tokens) {
      try {
        const parsedTokens = JSON.parse(tokens);
        if (parsedTokens?.access) {
          config.headers.Authorization = `Bearer ${parsedTokens.access}`;
        }
      } catch {
        localStorage.removeItem('tokens');
      }
    }

    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor -> refresh expired access token on 401 before logging out
API.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    const status = error.response?.status;

    if (
      status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('/auth/login/') &&
      !originalRequest.url?.includes('/auth/register/') &&
      !originalRequest.url?.includes('/auth/refresh/')
    ) {
      const stored = localStorage.getItem('tokens');
      if (stored) {
        try {
          const parsed = JSON.parse(stored);
          if (parsed?.refresh) {
            originalRequest._retry = true;
            if (!refreshPromise) {
              refreshPromise = axios
                .post(`${API_BASE_URL}auth/refresh/`, { refresh: parsed.refresh }, { timeout: 10000 })
                .then((res) => {
                  const nextTokens = {
                    access: res.data.access,
                    refresh: res.data.refresh || parsed.refresh,
                  };
                  localStorage.setItem('tokens', JSON.stringify(nextTokens));
                  return nextTokens.access;
                })
                .finally(() => {
                  refreshPromise = null;
                });
            }
            const newAccess = await refreshPromise;
            originalRequest.headers.Authorization = `Bearer ${newAccess}`;
            return API(originalRequest);
          }
        } catch {
          clearAuthAndRedirect();
          return Promise.reject(error);
        }
      }
      clearAuthAndRedirect();
    }

    return Promise.reject(error);
  }
);

// AUTH APIs
export const login = (data) => API.post('/auth/login/', data);
export const register = (data) => API.post('/auth/register/', data);

// DASHBOARD APIs
export const fetchJobs = () => API.get('/jobs/');
export const fetchEquipment = () => API.get('/equipment/');
export const fetchNotifications = () => API.get('/notifications/');

// EQUIPMENT APIs
export const createEquipmentListing = (data) => API.post('/equipment/', data);
export const updateEquipmentListing = (id, data) => API.put(`/equipment/${id}/`, data);

// JOB APIs
export const createJob = (data) => API.post('/jobs/', data);
export const getJobs = () => API.get('/jobs/');
export const getNearbyJobs = () => API.get('/jobs/nearby/');
export const getJob = (jobId) => API.get(`/jobs/${jobId}/`);
export const updateJob = (jobId, data) => API.put(`/jobs/${jobId}/`, data);
export const deleteJob = (jobId) => API.delete(`/jobs/${jobId}/`);
export const applyForJob = (jobId, data) => API.post(`/jobs/${jobId}/apply/`, data);
export const getJobApplications = (jobId) => API.get(`/jobs/${jobId}/applications/`);
export const respondToApplication = (jobId, data) => API.post(`/jobs/${jobId}/respond_to_application/`, data);
export const getLabourCount = (params) => API.get('/jobs/labour_count/', { params });
export const getMyJobApplications = () => API.get('/job-applications/');
export const updateJobApplication = (applicationId, data) => API.put(`/job-applications/${applicationId}/`, data);

// TODOS APIs
export const todosApi = {
  getAll: () => API.get('/todos/').then((res) => res.data),
  get: (id) => API.get(`/todos/${id}/`).then((res) => res.data),
  create: (todo) => API.post('/todos/', todo).then((res) => res.data),
  update: (id, todo) => API.put(`/todos/${id}/`, todo).then((res) => res.data),
  remove: (id) => API.delete(`/todos/${id}/`).then((res) => res.data),
};

export default API;
