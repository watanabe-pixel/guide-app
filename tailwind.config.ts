import type { Config } from 'tailwindcss';
const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: { ink: { 950: '#0b1220', 900: '#111a2e', 800: '#18233b', 700: '#24314d', 600: '#34425f' }, gold: { 400: '#fbbf24', 500: '#f59e0b' } },
      keyframes: {
        ring: { '0%': { boxShadow: '0 0 0 0 rgba(251,191,36,.9)' }, '70%': { boxShadow: '0 0 0 14px rgba(251,191,36,0)' }, '100%': { boxShadow: '0 0 0 0 rgba(251,191,36,0)' } },
        pop: { '0%': { transform: 'scale(.9)', opacity: '0' }, '100%': { transform: 'scale(1)', opacity: '1' } },
      },
      animation: { ring: 'ring 1.2s ease-out infinite', pop: 'pop .18s ease-out' },
    },
  },
  plugins: [],
};
export default config;
