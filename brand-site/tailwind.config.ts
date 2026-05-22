import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./src/**/*.{ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#162032",
        body: "#5E6B82",
        muted: "#8A94A8",
        brand: "#4B74FF",
        "brand-hover": "#365CE5",
        "cool-soft": "#DCE8FF",
        "cool-strong": "#C7DAFF",
        "warm-soft": "#FFE7D6",
        "warm-strong": "#FFD8C2",
        "violet-mist": "#ECE8FF"
      },
      boxShadow: {
        glass: "0 24px 80px rgba(28, 58, 120, 0.10)",
        beam: "0 0 0 1px rgba(115,130,170,0.14), 0 20px 56px rgba(75,116,255,0.14)"
      },
      backgroundImage: {
        "hero-mesh":
          "radial-gradient(circle at 18% 18%, rgba(255,231,214,0.54), transparent 26%), radial-gradient(circle at 82% 16%, rgba(220,232,255,0.68), transparent 28%), radial-gradient(circle at 52% 74%, rgba(236,232,255,0.42), transparent 24%)"
      }
    }
  },
  plugins: []
};

export default config;
