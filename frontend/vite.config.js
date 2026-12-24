import { defineConfig } from 'vite'
export default defineConfig({
  server: {
    proxy: {
      '/api': process.env.DJANGO_URL || 'http://127.0.0.1:8000',
      '/media': process.env.DJANGO_URL || 'http://127.0.0.1:8000',
      '/admin': process.env.DJANGO_URL || 'http://127.0.0.1:8000'
    }
  }
})
