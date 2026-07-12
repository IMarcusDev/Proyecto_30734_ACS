export default defineNuxtRouteMiddleware(() => {
  // La sesión y el rol viven en el JWT de localStorage: solo se comprueba en cliente
  if (import.meta.server) return

  const { isLoggedIn, role } = useApi()

  if (!isLoggedIn.value) {
    return navigateTo('/login')
  }

  // Rutas de administración: un firmante que llegue aquí vuelve a lo suyo
  if (role.value !== 'admin') {
    return navigateTo('/certificados')
  }
})
