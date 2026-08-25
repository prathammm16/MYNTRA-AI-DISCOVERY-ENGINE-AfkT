/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "Helvetica Neue", "Arial", "sans-serif"],
      },
      colors: {
        myntra: {
          pink: "#FF3F6C",
          pinkHover: "#E02F57",
          pinkLight: "#FFF0F3",
          orange: "#F16521",
          dark: "#1E2330",
          darker: "#141824",
          card: "#FFFFFF",
          border: "#E5E7EB",
          text: "#1E2330",
          muted: "#6B7280"
        }
      }
    },
  },
  plugins: [],
};
