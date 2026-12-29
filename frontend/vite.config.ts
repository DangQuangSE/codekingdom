import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    // Cùng domain với API như lúc deploy, nên không cần CORS và cookie hoạt động bình thường.
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
