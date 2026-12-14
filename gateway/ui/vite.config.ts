import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";
export default defineConfig({
  build: { license: { fileName: "assets/licenses.md" } },
  plugins: [tailwindcss()],
});
