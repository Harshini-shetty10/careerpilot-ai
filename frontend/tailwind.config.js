/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        // Mission-control palette
        hull: "#0B0A15",       // near-black background, cockpit hull
        panel: "#171525",      // instrument panel surface
        panelLight: "#211E34", // raised panel / card surface
        line: "#38324B",       // hairline dividers, grid lines
        amber: "#C8FA84",      // primary instrument accent (HUD amber)
        amberDim: "#B8A8FF",
        cyan: "#B8A8FF",       // secondary data accent
        good: "#C8FA84",
        warn: "#F8C992",
        danger: "#FF9BA4",
        mist: "#A9A5BF",       // secondary text
        fog: "#F0EEF8",        // primary body text on dark
      },
      fontFamily: {
        display: ["Space Grotesk Variable", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      backgroundImage: {
        "grid-fade": "linear-gradient(180deg, rgba(200,250,132,0.06) 0%, rgba(200,250,132,0) 100%)",
      },
    },
  },
  plugins: [],
}
