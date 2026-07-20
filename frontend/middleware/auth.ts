export default defineNuxtRouteMiddleware(() => {
  if (import.meta.server) return

  const { isLoggedIn } = useApi()

  if (!isLoggedIn.value) {
    return navigateTo('/login')
  }
})
