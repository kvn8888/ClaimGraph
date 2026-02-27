/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        verified: '#22c55e',
        contradicted: '#ef4444',
        pending: '#eab308',
        unverified: '#6b7280',
      },
    },
  },
  plugins: [],
}
