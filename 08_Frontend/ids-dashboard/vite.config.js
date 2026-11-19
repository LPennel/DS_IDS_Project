import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server: http://localhost:5173 (must match the CORS origins allowed in
// 05_Backend_API\src\main.py)
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
});
