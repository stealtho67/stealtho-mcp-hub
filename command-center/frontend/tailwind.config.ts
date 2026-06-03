import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        stealtho: {
          dark: "#0a0e1a",
          darker: "#060912",
          navy: "#0f1829",
          blue: "#1a2d4a",
          "blue-light": "#2a4a7a",
          cyan: "#00d4ff",
          green: "#00ff88",
          amber: "#ffb800",
          red: "#ff3366",
          gray: "#4a5568",
          "gray-light": "#7a8da8",
          surface: "#111827",
          border: "#1e293b",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
