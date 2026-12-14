/**
 * Servicio de autenticación OIDC con Keycloak usando Authorization Code Flow + PKCE (S256).
 *
 * Seguridad:
 * - Los tokens (accessToken, refreshToken, idToken) se mantienen únicamente en memoria
 *   dentro de la instancia de keycloak-js (no se almacenan en localStorage).
 */
import Keycloak from 'keycloak-js'
import { reactive } from 'vue'

const keycloak = new Keycloak({
  url: import.meta.env.VITE_KEYCLOAK_URL || 'http://localhost:8081',
  realm: import.meta.env.VITE_KEYCLOAK_REALM || 'inventory-realm',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID || 'inventory-frontend',
})

export const authState = reactive({
  initialized: false,
  authenticated: false,
  username: '',
  roles: [],
})

function syncUserFromToken() {
  authState.authenticated = Boolean(keycloak.authenticated)
  if (keycloak.authenticated && keycloak.tokenParsed) {
    authState.username = keycloak.tokenParsed.preferred_username || keycloak.subject || 'usuario'
    const realmRoles = keycloak.tokenParsed.realm_access?.roles || []
    authState.roles = realmRoles.filter((r) => r === 'ADMINISTRADOR' || r === 'OPERADOR')
  } else {
    authState.username = ''
    authState.roles = []
  }
}

export async function initAuth() {
  if (authState.initialized) return authState.authenticated

  try {
    const authenticated = await keycloak.init({
      onLoad: 'check-sso',
      pkceMethod: 'S256',
      checkLoginIframe: false,
    })
    authState.initialized = true
    syncUserFromToken()

    // Renovar el token automáticamente antes de que expire
    keycloak.onTokenExpired = async () => {
      try {
        await keycloak.updateToken(30)
        syncUserFromToken()
      } catch {
        await logout()
      }
    }

    return authenticated
  } catch (err) {
    console.error('Error al inicializar Keycloak OIDC:', err)
    authState.initialized = true
    authState.authenticated = false
    return false
  }
}

export async function login() {
  await keycloak.login({
    redirectUri: `${window.location.origin}/dashboard`,
  })
}

export async function logout() {
  authState.authenticated = false
  authState.username = ''
  authState.roles = []
  await keycloak.logout({
    redirectUri: `${window.location.origin}/login`,
  })
}

export async function getValidToken() {
  if (!keycloak.authenticated) return null
  try {
    await keycloak.updateToken(30)
    syncUserFromToken()
    return keycloak.token
  } catch {
    await logout()
    return null
  }
}

export function hasRole(role) {
  return authState.roles.includes(role)
}

export function isAdmin() {
  return hasRole('ADMINISTRADOR')
}
