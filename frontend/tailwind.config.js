/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        // Mission-control palette
        hull: "#0B0E14",       // near-black background, cockpit hull
        panel: "#12161F",      // instrument panel surface
        panelLight: "#1A1F2C", // raised panel / card surface
        line: "#262C3A",       // hairline dividers, grid lines
        amber: "#FFB020",      // primary instrument accent (HUD amber)
        amberDim: "#8A5E1E",
        cyan: "#4FD1D9",       // secondary data accent
        good: "#4ADE80",
        warn: "#FBBF24",
        danger: "#F87171",
        mist: "#8B94A8",       // secondary text
        fog: "#C7CDDB",        // primary body text on dark
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      backgroundImage: {
        "grid-fade": "linear-gradient(180deg, rgba(255,176,32,0.06) 0%, rgba(255,176,32,0) 100%)",
      },
    },
  },
  plugins: [],
}
