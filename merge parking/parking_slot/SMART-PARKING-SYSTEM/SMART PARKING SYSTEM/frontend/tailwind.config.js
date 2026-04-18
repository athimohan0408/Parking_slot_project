/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#818cf8',
          dark: '#6366f1',
        },
        success: '#10b981',
        danger: '#ef4444',
        warning: '#f59e0b',
        bg: '#030712',
      }
    },
  },
  plugins: [],
}
