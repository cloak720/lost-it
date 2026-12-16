import { fileURLToPath } from "node:url";
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// During development, forward API and image requests to the Flask server.
// If Flask runs on another port, set API_PORT in frontend/.env.local (e.g. API_PORT=5050).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, fileURLToPath(new URL(".", import.meta.url)), "");
  const api = `http://127.0.0.1:${env.API_PORT || 5000}`;

  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        "/api": api,
        "/uploads": api,
      },
    },
  };
});
