/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        espresso: {
          950: '#140d0a',
          900: '#1b120e',
          800: '#2b1b14',
          700: '#3d2316',
        },
        wood: {
          700: '#4a2c1d',
          600: '#5a3623',
          500: '#6b4028',
          400: '#8c5a37',
        },
        parchment: {
          100: '#f6e7c8',
          200: '#f2e4c9',
          300: '#dfcba9',
          400: '#c9b28d',
          900: '#261811',
          700: '#634636',
        },
        brass: {
          300: '#f5cb73',
          400: '#e8a838',
          500: '#d99b38',
          700: '#9c681c',
        },
        crimson: {
          400: '#d64c3c',
          500: '#b83a2d',
          700: '#7f2319',
          900: '#591610',
        },
        sage: {
          400: '#6ba362',
          500: '#4d7c46',
          700: '#355730',
        },
      },
      boxShadow: {
        dossier: '0 14px 32px rgba(10, 5, 2, 0.72), inset 0 1px 0 rgba(255, 238, 204, 0.08)',
        woodHud: 'inset 0 2px 0 #8a573b, 0 5px 0 #120905',
        waxSeal: 'inset 0 2px 0 #e66e5e, 0 5px 0 #3b0d09',
        brassBtn: 'inset 0 2px 0 #b88154, 0 3px 0 #140a05',
      },
    },
  },
  plugins: [],
};
