/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Consolas', 'monospace'],
      },
      colors: {
        tinta: '#1f2433',
        marca: { 50: '#eef4ff', 100: '#dbe6ff', 500: '#3b5bdb', 600: '#2f4ac0', 700: '#26399a' },
      },
    },
  },
  plugins: [],
};
