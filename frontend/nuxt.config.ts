export default defineNuxtConfig({
  compatibilityDate: '2026-01-01',
  devServer: { port: 3001 },
  css: ['~/assets/css/main.css'],
  app: {
    head: {
      title: 'SelloDigital — Firma y Validación Criptográfica',
      htmlAttrs: { lang: 'es' },
      meta: [
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'description', content: 'Plataforma segura de firma digital y validación criptográfica' },
      ],
      link: [
        // Tipografías v3 (UI_DESIGN_SYSTEM §5): Inter (UI), Source Serif 4 (documento), JetBrains Mono (evidencia)
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        {
          rel: 'stylesheet',
          href: 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&family=JetBrains+Mono:wght@400;600&display=swap',
        },
      ],
    },
  },
  runtimeConfig: {
    public: {
      // URL del API Gateway (NestJS)
      apiBase: process.env.NUXT_PUBLIC_API_BASE ?? 'http://localhost:3000',
    },
  },
})
