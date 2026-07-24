import axios from 'axios';

const baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const api = axios.create({
  baseURL
});

export const authHeader = (token) => ({
  headers: { Authorization: 'Bearer ' + token }
});
