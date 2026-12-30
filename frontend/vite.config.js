import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
  },
  build: {
    sourcemap: false,
    cssCodeSplit: true,
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            {
              name: "react-vendor",
              test: /node_modules[\\/](react|react-dom|react-router|react-router-dom)[\\/]/,
            },
            {
              name: "query-http",
              test: /node_modules[\\/](@tanstack|axios)[\\/]/,
            },
            {
              name: "markdown",
              test: /node_modules[\\/](react-markdown|remark-|unified|mdast-|micromark|hast-)[\\/]/,
            },
            {
              name: "charts",
              test: /node_modules[\\/](recharts|d3-|victory-vendor)[\\/]/,
            },
          ],
        },
      },
    },
  },
});
