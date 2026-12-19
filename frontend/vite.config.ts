import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  // The backend URL lives in one place: VITE_API_URL (default http://localhost:8000).
  // envDir is "." (the frontend folder, which is the current working directory
  // when Vite runs) so no Node "process" types are required.
  const env = loadEnv(mode, '.', '');
  const apiUrl = env.VITE_API_URL ?? 'http://localhost:8000';

  return {
    plugins: [react()],
    server: {
      port: 5173,
      // Proxy /api/* to the backend so the browser never makes a cross-origin
      // request (avoids CORS). The /api prefix is stripped before forwarding.
      proxy: {
        '/api': {
          target: apiUrl,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ''),
        },
      },
    },
  };
});
