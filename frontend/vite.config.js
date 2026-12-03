import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // запросы /api/* перенаправляются на Flask-сервер:
    // браузер видит один адрес, поэтому cookie сессии работают без CORS
    proxy: {
      '/api': 'http://127.0.0.1:5000',
    },
  },
})
