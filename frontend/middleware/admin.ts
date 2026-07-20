export default defineNuxtRouteMiddleware(() => {
  if (import.meta.server) return

  const { isLoggedIn, role } = useApi()

  if (!isLoggedIn.value) {
    return navigateTo('/login')
  }

  if (role.value !== 'admin') {
    return navigateTo('/certificados')
  }
})
