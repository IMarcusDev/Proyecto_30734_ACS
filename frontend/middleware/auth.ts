export default defineNuxtRouteMiddleware(() => {
  // La sesión vive en localStorage: la comprobación solo aplica en cliente
  if (import.meta.server) return

  const { isLoggedIn } = useApi()

  if (!isLoggedIn.value) {
    return navigateTo('/login')
  }
})
