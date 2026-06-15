import axios from 'axios';
import { QueryClient } from '@tanstack/react-query';

import { API_BASE_URL } from '@/config';

export const api = axios.create({
  baseURL: API_BASE_URL,
  // Generous timeout so the first request can survive a free-tier server
  // cold start (Render can take ~30-50s to wake from idle).
  timeout: 60000,
});

// --- JWT injection -------------------------------------------------------- //
let authToken: string | null = null;

export function setAuthToken(token: string | null) {
  authToken = token;
}

api.interceptors.request.use((config) => {
  if (authToken) {
    config.headers.Authorization = `Bearer ${authToken}`;
  }
  return config;
});

// --- Auto sign-out on 401 ------------------------------------------------- //
let onUnauthorized: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null) {
  onUnauthorized = handler;
}

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401 && onUnauthorized) {
      onUnauthorized();
    }
    return Promise.reject(error);
  },
);

// --- React Query ---------------------------------------------------------- //
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, staleTime: 30_000 },
  },
});
