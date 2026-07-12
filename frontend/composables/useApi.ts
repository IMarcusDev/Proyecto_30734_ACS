interface JwtPayload {
  sub: string
  role: string
  exp: number
}

const accessToken = ref<string | null>(null)
const refreshToken = ref<string | null>(null)

function decode(token: string): JwtPayload | null {
  try {
    return JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
  } catch {
    return null
  }
}

export function useApi() {
  const config = useRuntimeConfig()
  const base = config.public.apiBase

  if (import.meta.client && accessToken.value === null) {
    accessToken.value = localStorage.getItem('access_token')
    refreshToken.value = localStorage.getItem('refresh_token')
  }

  const payload = computed(() => (accessToken.value ? decode(accessToken.value) : null))
  const isLoggedIn = computed(() => payload.value !== null && payload.value.exp * 1000 > Date.now())
  const userId = computed(() => (payload.value ? parseInt(payload.value.sub, 10) : null))
  const role = computed(() => payload.value?.role ?? 'public')

  function setTokens(access: string | null, refresh: string | null) {
    accessToken.value = access
    refreshToken.value = refresh

    if (import.meta.client) {
      if (access) localStorage.setItem('access_token', access)
      else localStorage.removeItem('access_token')

      if (refresh) localStorage.setItem('refresh_token', refresh)
      else localStorage.removeItem('refresh_token')
    }
  }

  async function tryRefresh(): Promise<boolean> {
    if (!refreshToken.value) return false

    try {
      const pair = await $fetch<{ access_token: string; refresh_token: string }>(
        `${base}/auth/refresh`,
        { method: 'POST', body: { refresh_token: refreshToken.value } },
      )

      setTokens(pair.access_token, pair.refresh_token)

      return true
    } catch {
      setTokens(null, null)

      return false
    }
  }

  // Wrapper de $fetch: agrega el Bearer y reintenta una vez tras refresh en 401
  async function api<T>(path: string, options: Record<string, any> = {}): Promise<T> {
    const doFetch = () =>
      $fetch<T>(`${base}${path}`, {
        ...options,
        headers: {
          ...(options.headers ?? {}),
          ...(accessToken.value ? { Authorization: `Bearer ${accessToken.value}` } : {}),
        },
      })

    try {
      return await doFetch()
    } catch (error: any) {
      if (error?.status === 401 && (await tryRefresh())) {
        return await doFetch()
      }

      throw error
    }
  }

  async function login(username: string, password: string) {
    const pair = await $fetch<{ access_token: string; refresh_token: string }>(`${base}/auth/`, {
      method: 'POST',
      body: { username, password },
    })

    setTokens(pair.access_token, pair.refresh_token)
  }

  async function register(username: string, password: string, name: string, email: string) {
    await $fetch(`${base}/users/`, { method: 'POST', body: { username, password, name, email } })
  }

  async function forgotPassword(email: string) {
    await $fetch(`${base}/auth/forgot-password`, { method: 'POST', body: { email } })
  }

  async function resetPassword(token: string, newPassword: string) {
    await $fetch(`${base}/auth/reset-password`, {
      method: 'POST',
      body: { token, new_password: newPassword },
    })
  }

  async function logout() {
    try {
      await api('/auth/logout', { method: 'POST' })
    } catch {
      // el token pudo expirar; la sesión local se cierra igual
    }

    setTokens(null, null)
  }

  return {
    base,
    api,
    login,
    register,
    logout,
    forgotPassword,
    resetPassword,
    isLoggedIn,
    userId,
    role,
  }
}

export function apiError(error: any): string {
  return error?.data?.detail ?? error?.message ?? 'Error inesperado'
}
