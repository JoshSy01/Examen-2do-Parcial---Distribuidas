/**
 * Cliente HTTP Axios configurado con interceptor JWT y manejo uniforme de errores.
 */
import axios from 'axios'
import { getValidToken, login } from './auth'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Adjunta el token Bearer vigente en cada petición sin usar localStorage
api.interceptors.request.use(async (config) => {
  const token = await getValidToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Extrae mensajes claros del formato estándar de error del backend FastAPI
export function extractErrorMessage(error) {
  if (error.response?.data?.error?.message) {
    return error.response.data.error.message
  }
  if (error.response?.status === 401) {
    return 'Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.'
  }
  if (error.response?.status === 403) {
    return 'No tienes permisos para realizar esta acción.'
  }
  if (error.code === 'ECONNABORTED' || !error.response) {
    return 'No se pudo conectar con el servidor de inventario.'
  }
  return 'Ocurrió un error inesperado al procesar la solicitud.'
}

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Si el backend rechaza el token, redirigir a Keycloak si corresponde
      console.warn('Solicitud rechazada con 401 Unauthorized')
    }
    return Promise.reject(error)
  }
)

export default api
