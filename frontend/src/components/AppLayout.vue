<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-brand">Inventory Manager</div>
      <nav class="nav-links">
        <router-link to="/dashboard" class="nav-link">Dashboard</router-link>
        <router-link to="/products" class="nav-link">Productos</router-link>
        <router-link v-if="isAdmin()" to="/products/new" class="nav-link">
          + Nuevo Producto
        </router-link>
        <router-link to="/movements/new" class="nav-link">
          Entradas y Salidas
        </router-link>
        <router-link to="/movements" class="nav-link">Historial</router-link>
      </nav>
    </aside>

    <div class="main-area">
      <header class="topbar">
        <strong>Sistema de Gestión de Inventario</strong>
        <div class="user-badge">
          <span>{{ authState.username }}</span>
          <span v-for="role in authState.roles" :key="role" class="role-pill">
            {{ role }}
          </span>
          <button class="btn btn-secondary btn-sm" @click="logout">
            Cerrar sesión
          </button>
        </div>
      </header>

      <main class="content">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import { authState, isAdmin, logout } from '../services/auth'
</script>
