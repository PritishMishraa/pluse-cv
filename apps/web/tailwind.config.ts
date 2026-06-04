import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#17201c",
        panel: "#f7f7f2",
        mist: "#eef2f1",
        line: "#d7ddd5",
        pulse: "#c5334a",
        leaf: "#2f7d57",
        amber: "#c8831a",
      },
    },
  },
  plugins: [],
} satisfies Config;
