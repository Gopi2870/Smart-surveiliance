export const APP_CONFIG = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  appName: 'Smart Surveillance System Pro',
  requestTimeoutMs: 15000,
} as const;
