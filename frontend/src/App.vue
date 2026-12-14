<template>
  <div class="toast-container">
    <div
      v-for="item in notificationState.items"
      :key="item.id"
      class="toast"
      :class="item.type === 'error' ? 'toast-error' : 'toast-success'"
    >
      <span>{{ item.message }}</span>
      <button
        class="btn btn-sm"
        style="background: rgba(255,255,255,0.2); color: #fff;"
        @click="dismissNotification(item.id)"
      >
        ✕
      </button>
    </div>
  </div>

  <AppLayout v-if="authState.authenticated && $route.name !== 'login'">
    <router-view />
  </AppLayout>
  <router-view v-else />
</template>

<script setup>
import AppLayout from './components/AppLayout.vue'
import { authState } from './services/auth'
import { dismissNotification, notificationState } from './stores/notifications'
</script>
