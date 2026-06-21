import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function spaBypass(req: any) {
  if (!req.headers['authorization']) return '/index.html'
}

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/auth': { target: 'http://localhost:8080', changeOrigin: true },
      '/consumers': { target: 'http://localhost:8080', changeOrigin: true },
      '/providers': { target: 'http://localhost:8080', changeOrigin: true },
      '/operators': { target: 'http://localhost:8080', changeOrigin: true },
      '/points': { target: 'http://localhost:8080', changeOrigin: true },
      '/reservations': { target: 'http://localhost:8080', changeOrigin: true },
      '/integrations': { target: 'http://localhost:8080', changeOrigin: true },
      '/usage': { target: 'http://localhost:8080', changeOrigin: true },
      '/health': { target: 'http://localhost:8080', changeOrigin: true },
      '/analytics': { target: 'http://localhost:8080', changeOrigin: true },
      '/provider': { target: 'http://localhost:8080', changeOrigin: true, bypass: spaBypass },
      '/operator': { target: 'http://localhost:8080', changeOrigin: true, bypass: spaBypass },
    },
  },
})
