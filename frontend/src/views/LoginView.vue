<template>
  <div class="login-wrapper">
    <div class="card login-card">
      <h1 style="margin-top: 0;">Inventory Manager</h1>
      <p style="color: var(--text-muted); margin-bottom: 1.5rem;">
        Sistema de Gestión de Inventario con autenticación OpenID Connect (Keycloak + PKCE).
      </p>

      <button class="btn btn-primary" style="width: 100%; padding: 0.75rem;" @click="handleLogin">
        Iniciar sesión con Keycloak
      </button>

      <div
        style="
          margin-top: 1.5rem;
          text-align: left;
          background: #f8fafc;
          border: 1px solid var(--border);
          border-radius: 6px;
          padding: 0.9rem;
          font-size: 0.85rem;
        "
      >
        <strong>Usuarios de demostración:</strong>
        <ul style="margin: 0.5rem 0 0 1.1rem; padding: 0;">
          <li><code>admin</code> / <code>admin123</code> (Rol: ADMINISTRADOR)</li>
          <li><code>operador</code> / <code>operador123</code> (Rol: OPERADOR)</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { login } from '../services/auth'
import { notify } from '../stores/notifications'

async function handleLogin() {
  try {
    await login()
  } catch {
    notify('No fue posible conectar con Keycloak.', 'error')
  }
}
</script>
