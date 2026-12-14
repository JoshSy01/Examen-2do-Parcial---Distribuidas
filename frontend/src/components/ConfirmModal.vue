<template>
  <div v-if="visible" class="modal-backdrop">
    <div class="modal-box">
      <h3 style="margin-top: 0;">{{ title }}</h3>
      <p style="color: var(--text-muted);">{{ message }}</p>
      <div style="display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 1.25rem;">
        <button class="btn btn-secondary" @click="$emit('cancel')">Cancelar</button>
        <button class="btn btn-danger" @click="$emit('confirm')">Confirmar</button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  visible: Boolean,
  title: { type: String, default: 'Confirmar acción' },
  message: { type: String, default: '¿Estás seguro?' },
})

defineEmits(['confirm', 'cancel'])
</script>
