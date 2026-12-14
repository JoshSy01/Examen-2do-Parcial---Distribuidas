<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Dashboard</h2>
      <button class="btn btn-secondary btn-sm" @click="loadDashboard">Actualizar</button>
    </div>

    <div class="cards-grid">
      <div class="card">
        <div class="stat-label">Total de productos</div>
        <div class="stat-value">{{ summary.total_products }}</div>
      </div>
      <div class="card">
        <div class="stat-label">Productos con stock bajo</div>
        <div class="stat-value warn">{{ summary.low_stock_products }}</div>
      </div>
      <div class="card">
        <div class="stat-label">Movimientos registrados</div>
        <div class="stat-value">{{ summary.total_movements }}</div>
      </div>
      <div class="card">
        <div class="stat-label">Productos disponibles</div>
        <div class="stat-value">{{ summary.available_products.length }}</div>
      </div>
    </div>

    <div class="card" style="margin-bottom: 1.5rem;">
      <h3 style="margin-top: 0;">Productos disponibles</h3>
      <p v-if="summary.available_products.length === 0" style="color: var(--text-muted);">
        No hay productos con stock disponible.
      </p>
      <table v-else>
        <thead>
          <tr>
            <th>ID</th>
            <th>Producto</th>
            <th>Categoría</th>
            <th>Precio</th>
            <th>Stock</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in summary.available_products" :key="p.id">
            <td>#{{ p.id }}</td>
            <td>{{ p.name }}</td>
            <td>{{ p.category }}</td>
            <td>${{ Number(p.price).toFixed(2) }}</td>
            <td>
              {{ p.stock }}
              <span v-if="p.stock <= p.minimum_stock" class="badge badge-low">Bajo</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="card">
      <h3 style="margin-top: 0;">Últimos movimientos realizados</h3>
      <p v-if="summary.recent_movements.length === 0" style="color: var(--text-muted);">
        Aún no se han registrado movimientos.
      </p>
      <table v-else>
        <thead>
          <tr>
            <th>Producto</th>
            <th>Tipo</th>
            <th>Cantidad</th>
            <th>Usuario</th>
            <th>Fecha</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="m in summary.recent_movements" :key="m.id">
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

const summary = ref({
  total_products: 0,
  low_stock_products: 0,
  total_movements: 0,
  available_products: [],
  recent_movements: [],
})

function formatDate(iso) {
  return new Date(iso).toLocaleString('es-EC')
}

async function loadDashboard() {
  try {
    const { data } = await api.get('/dashboard')
    summary.value = data
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  }
}

onMounted(loadDashboard)
</script>
