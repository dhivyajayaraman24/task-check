import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

const backendTarget =
  process.env.BUILDIQ_BACKEND_URL || process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000';

export default defineConfig(({ mode }) => ({
  define: {
    __PULSEFIT_DEV_FIXTURES__: JSON.stringify(mode !== 'production'),
  },
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: backendTarget,
        changeOrigin: false,
        secure: false,
      },
    },
  },
  preview: {
    proxy: {
      '/api': {
        target: backendTarget,
        changeOrigin: false,
        secure: false,
      },
    },
  },
}));
