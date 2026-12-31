import path from 'node:path'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

const raiz = path.resolve(import.meta.dirname, '..')

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    // Uso sin internet e instalación. Nunca recarga solo: avisa y espera a "Actualizar".
    // En "npm run dev" no se activa.
    VitePWA({
      registerType: 'prompt',
      injectRegister: false,
      devOptions: { enabled: false },
      includeAssets: ['favicon.svg', 'apple-touch-icon.png'],
      manifest: {
        name: 'Practica tu balotario A-I',
        short_name: 'Balotario A-I',
        description: 'Practica las 200 preguntas del balotario A-I. Si fallas, ves la regla completa.',
        lang: 'es-PE',
        // Rutas relativas: funciona también en una subcarpeta (usuario.github.io/mtc-preguntas-app/).
        start_url: './',
        scope: './',
        display: 'standalone',
        background_color: '#ffffff',
        theme_color: '#ffc20e',
        icons: [
          { src: 'icono-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
          { src: 'icono-512.png', sizes: '512x512', type: 'image/png', purpose: 'any' },
          { src: 'icono-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        // Todo lo compilado: código, las 200 preguntas, imágenes, dibujos y fuentes.
        globPatterns: ['**/*.{js,css,html,svg,png,woff2,woff,json,webmanifest}'],
        // La imagen para compartir solo la leen las redes sociales: no hace falta sin conexión.
        globIgnores: ['compartir.png'],
        navigateFallback: 'index.html',
        cleanupOutdatedCaches: true,
      },
    }),
  ],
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
