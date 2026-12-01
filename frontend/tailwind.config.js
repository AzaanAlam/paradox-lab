/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        obsidian: {
          950: '#08090f',
          900: '#10131e',
          800: '#181d2d',
          700: '#252c42',
        },
        parchment: {
          100: '#f5efe0',
          300: '#c9bfa8',
        },
        accent: {
          amber: '#f59e0b',
          cyan: '#22d3ee',
          crimson: '#ef4444',
        },
      },
      boxShadow: {
        dossier: '0 10px 30px -10px rgba(0, 0, 0, 0.8), inset 0 1px 0 rgba(255, 255, 255, 0.05)',
        glowAmber: '0 0 24px rgba(245, 158, 11, 0.22)',
      },
    },
  },
  plugins: [],
};
