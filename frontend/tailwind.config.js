/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        zenze: {
          bg: '#0A0F0D',
          surface: '#141A17',
          card: 'rgba(20, 30, 25, 0.75)',
          lime: '#9ACD32',
          'lime-light': '#A8D44C',
          'lime-dark': '#7BA526',
          'lime-glow': 'rgba(154, 205, 50, 0.25)',
          gray: '#B0B0B0',
          muted: '#808A84',
          border: 'rgba(154, 205, 50, 0.2)',
          'border-subtle': 'rgba(255, 255, 255, 0.08)',
        },
        krishi: {
          50: '#f0fdf4',
          100: '#dcfce7',
          200: '#bbf7d0',
          300: '#86efac',
          400: '#4ade80',
          500: '#22c55e',
          600: '#16a34a',
          700: '#15803d',
          800: '#166534',
          900: '#14532d',
          dark: '#0f381e',
        },
        earth: {
          50: '#fefce8',
          100: '#fef9c3',
          200: '#fef08a',
          500: '#eab308',
          700: '#a16207',
          800: '#854d0e',
          900: '#713f12',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
