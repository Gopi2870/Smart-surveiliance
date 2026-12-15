import axios from 'axios';

const API_URL = 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Simple response interceptor for demo purposes
// In a real app, this would handle 401s by using the refresh token
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: (data: FormData) => api.post('/auth/login', data).then(res => res.data),
  register: (data: any) => api.post('/auth/register', data).then(res => res.data),
  me: () => api.get('/auth/me').then(res => res.data),
  changePassword: (data: any) => api.put('/auth/password', data).then(res => res.data),
};

export const adminApi = {
  getUsers: () => api.get('/admin/users').then(res => res.data),
  deleteUser: (id: number) => api.delete(`/admin/users/${id}`).then(res => res.data),
  getIncidents: () => api.get('/admin/incidents').then(res => res.data),
  getLogs: () => api.get('/admin/logs').then(res => res.data),
};

export const dashboardApi = {
  getStats: () => api.get('/incidents/dashboard-stats').then(res => res.data),
};

export const incidentsApi = {
  getAll: (skip = 0, limit = 100) => api.get(`/incidents/?skip=${skip}&limit=${limit}`).then(res => res.data),
  getById: (id: string | number) => api.get(`/incidents/${id}`).then(res => res.data),
  delete: (id: string | number) => api.delete(`/incidents/${id}`).then(res => res.data),
};

export const analyzeApi = {
  upload: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/analyze/', formData).then(res => res.data);
  }
};

export const notificationsApi = {
  getAll: () => api.get('/notifications/').then(res => res.data),
  markRead: (id: number) => api.put(`/notifications/${id}/read`).then(res => res.data),
};

export const reportsApi = {
  getAll: () => api.get('/reports/').then(res => res.data),
  download: (incidentId: number) => {
    return api.get(`/reports/${incidentId}`, { responseType: 'blob' })
      .then((response) => {
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `Report_INC_${incidentId}.pdf`);
        document.body.appendChild(link);
        link.click();
      });
  }
};
