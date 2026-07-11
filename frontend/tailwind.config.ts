import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Athlord "deep lab" palette.
        ink: "#0b0f1a",
        signal: "#4cc9f0",
        pulse: "#f72585",
      },
    },
  },
  plugins: [],
};

export default config;
