import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 120000,
});

export async function sendMessage(message, history = []) {
  try {
    const { data } = await apiClient.post('/chat', { message, history });
    return data;
  } catch (error) {
    if (error.response) {
      throw new Error(error.response.data?.detail || 'An unexpected error occurred.');
    } else if (error.request) {
      throw new Error('Cannot reach the server. Make sure the backend is running on port 8000.');
    } else {
      throw new Error(error.message || 'Something went wrong.');
    }
  }
}

export async function checkHealth() {
  try {
    const { data } = await apiClient.get('/');
    return data;
  } catch {
    throw new Error('Backend is not reachable.');
  }
}
