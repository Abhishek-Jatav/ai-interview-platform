import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // "Console" palette -- deep ink navy / warm bone, not the generic
        // cream+terracotta or near-black+acid-green defaults.
        ink: {
          950: "#0B0D13",
          900: "#12141C",
          800: "#1B1E29",
          700: "#262A38",
          600: "#3A3F52",
          500: "#565C74",
        },
        bone: {
          50: "#F7F5EF",
          100: "#EFECE2",
          200: "#E2DDCF",
          300: "#CFC8B4",
        },
        amber: {
          // Signature accent -- a REC-light warmth, used for "processing"
          // states, primary actions, and the waveform pulse.
          400: "#E8A94F",
          500: "#D98E2B",
          600: "#B8721E",
        },
        indigo: {
          // Decisions
          400: "#8B8FE0",
          500: "#6366C4",
          600: "#4A4DA0",
        },
        teal: {
          // Action items
          400: "#5FC9BA",
          500: "#3DA895",
          600: "#2C8577",
        },
        rose: {
          // Errors only
          400: "#E88497",
          500: "#D65C74",
          600: "#B5405A",
        },
      },
      fontFamily: {
        display: ["var(--font-fraunces)", "Georgia", "serif"],
        body: ["var(--font-inter)", "system-ui", "sans-serif"],
        mono: ["var(--font-plex-mono)", "ui-monospace", "monospace"],
      },
      keyframes: {
        "waveform-idle": {
          "0%, 100%": { transform: "scaleY(0.3)" },
          "50%": { transform: "scaleY(0.5)" },
        },
        "waveform-active": {
          "0%, 100%": { transform: "scaleY(0.25)" },
          "25%": { transform: "scaleY(1)" },
          "50%": { transform: "scaleY(0.45)" },
          "75%": { transform: "scaleY(0.85)" },
        },
      },
      animation: {
        "waveform-idle": "waveform-idle 2.4s ease-in-out infinite",
        "waveform-active": "waveform-active 1.1s ease-in-out infinite",
      },
      borderRadius: {
        card: "0.875rem",
      },
    },
  },
  plugins: [],
};

export default config;
