import axios from 'axios';

/**
 * LEARNING NOTE: Creating a custom Axios instance lets us set default
 * config (baseURL, headers) in one place. All API calls import this
 * instance instead of plain axios, so we get consistent behavior.
 */
const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * REQUEST INTERCEPTOR
 * Runs before every request. We attach the JWT token from localStorage
 * so the server can authenticate the user.
 *
 * LEARNING NOTE: Interceptors are a powerful Axios pattern. They let
 * you modify requests/responses globally without repeating code in
 * every API call.
 */
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

/**
 * RESPONSE INTERCEPTOR
 * Runs after every response. If we get a 401 (Unauthorized), the token
 * is invalid/expired — clear it and redirect to login.
 *
 * LEARNING NOTE: This is a centralized way to handle auth failures.
 * Without this, you'd need try/catch blocks checking for 401 in every
 * component that makes API calls.
 */
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token');
      // Only redirect if we're not already on an auth page
      if (
        !window.location.pathname.includes('/login') &&
        !window.location.pathname.includes('/register')
      ) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
