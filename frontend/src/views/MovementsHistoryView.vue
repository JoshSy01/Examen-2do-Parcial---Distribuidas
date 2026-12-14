<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Historial de Movimientos</h2>
      <router-link to="/movements/new" class="btn btn-primary">
        + Registrar Movimiento
      </router-link>
    </div>

    <div class="card">
      <p v-if="movements.length === 0" style="color: var(--text-muted);">
        No hay movimientos registrados todavía.
      </p>

      <table v-else>
        <thead>
          <tr>
            <th>ID</th>
            <th>Producto</th>
            <th>Tipo</th>
            <th>Cantidad</th>
            <th>Usuario responsable</th>
            <th>Fecha</th>
            <th>Observación</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="m in movements" :key="m.id">
            <td>#{{ m.id }}</td>
            <td>{{ m.product_name }}</td>
            <td>
              <span
                class="badge"
                :class="m.movement_type === 'ENTRADA' ? 'badge-in' : 'badge-out'"
              >
                {{ m.movement_type }}
              </span>
            </td>
            <td>{{ m.quantity }}</td>
            <td>{{ m.user_id }}</td>
            <td>{{ formatDate(m.created_at) }}</td>
            <td>{{ m.observation || '—' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api, { extractErrorMessage } from '../services/api'
import { notify } from '../stores/notifications'

const movements = ref([])

function formatDate(iso) {
  return new Date(iso).toLocaleString('es-EC')
}

async function loadMovements() {
  try {
    const { data } = await api.get('/movements')
    movements.value = data
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  }
}

onMounted(loadMovements)
</script>
