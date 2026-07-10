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
    },
  },
  runtimeConfig: {
    public: {
      // URL del API Gateway (NestJS)
      apiBase: process.env.NUXT_PUBLIC_API_BASE ?? 'http://localhost:3000',
    },
  },
})
