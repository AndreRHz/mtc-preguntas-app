import path from 'node:path'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const raiz = path.resolve(import.meta.dirname, '..')

export default defineConfig({
  plugins: [react(), tailwindcss()],
  base: './',
  // Nada incrustado en el código: cada SVG queda como archivo con su nombre
  // (las pruebas lo buscan por el nombre).
  build: { assetsInlineLimit: 0 },
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, 'src'),
      '@datos': path.join(raiz, 'datos'),
    },
  },
  // En desarrollo, Vite solo sirve archivos de app/. Permitimos también datos/.
  server: { fs: { allow: [import.meta.dirname, path.join(raiz, 'datos')] } },
})
