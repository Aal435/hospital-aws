import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth Services
export const authService = {
  register: (email, password) => api.post('/auth/register', { email, password }),
  login: (email, password) => api.post('/auth/login', { email, password }),
  logout: () => api.post('/auth/logout'),
  getCurrentUser: () => api.get('/auth/me')
};

// Patient Services
export const patientService = {
  getAll: () => api.get('/patients'),
  getOne: (id) => api.get(`/patients/${id}`),
  create: (data) => api.post('/patients', data),
  update: (id, data) => api.put(`/patients/${id}`, data),
  delete: (id) => api.delete(`/patients/${id}`)
};

// Service Services
export const serviceService = {
  getAll: () => api.get('/services'),
  getOne: (id) => api.get(`/services/${id}`),
  create: (data) => api.post('/services', data),
  update: (id, data) => api.put(`/services/${id}`, data),
  delete: (id) => api.delete(`/services/${id}`)
};

// Appointment Services
export const appointmentService = {
  getAll: () => api.get('/appointments'),
  getOne: (id) => api.get(`/appointments/${id}`),
  getByPatient: (patientId) => api.get(`/appointments/patient/${patientId}`),
  create: (data) => api.post('/appointments', data),
  update: (id, data) => api.put(`/appointments/${id}`, data),
  delete: (id) => api.delete(`/appointments/${id}`)
};

// Medical Records Services
export const medicalRecordService = {
  getAll: () => api.get('/medical/records'),
  getOne: (id) => api.get(`/medical/records/${id}`),
  create: (formData) => api.post('/medical/records', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  update: (id, data) => api.put(`/medical/records/${id}`, data),
  delete: (id) => api.delete(`/medical/records/${id}`)
};

// Medication Services
export const medicationService = {
  getAll: () => api.get('/medical/medications'),
  getOne: (id) => api.get(`/medical/medications/${id}`),
  getByPatient: (patientId) => api.get(`/medical/patient/${patientId}/medications`),
  create: (data) => api.post('/medical/medications', data),
  update: (id, data) => api.put(`/medical/medications/${id}`, data),
  delete: (id) => api.delete(`/medical/medications/${id}`)
};

// Environmental Health Services
export const environmentalService = {
  getReport: () => api.get('/reports/environmental'),
  addMetric: (data) => api.post('/reports/environmental/add', data)
};

export default api;
