<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">Listado de Productos</h2>
      <router-link v-if="isAdmin()" to="/products/new" class="btn btn-primary">
        + Nuevo Producto
      </router-link>
    </div>

    <div class="card">
      <div class="form-group" style="max-width: 340px;">
        <input
          v-model="search"
          type="text"
          class="form-control"
          placeholder="Buscar por nombre o categoría..."
        />
      </div>

      <p v-if="filteredProducts.length === 0" style="color: var(--text-muted);">
        No se encontraron productos.
      </p>

      <table v-else>
        <thead>
          <tr>
            <th>ID</th>
            <th>Nombre</th>
            <th>Categoría</th>
            <th>Precio</th>
            <th>Stock</th>
            <th>Mínimo</th>
            <th v-if="isAdmin()">Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in filteredProducts" :key="p.id">
            <td>#{{ p.id }}</td>
            <td>
              <strong>{{ p.name }}</strong>
              <div v-if="p.description" style="font-size: 0.8rem; color: var(--text-muted);">
                {{ p.description }}
              </div>
            </td>
            <td>{{ p.category }}</td>
            <td>${{ Number(p.price).toFixed(2) }}</td>
            <td>
              {{ p.stock }}
              <span v-if="p.stock <= p.minimum_stock" class="badge badge-low">Stock bajo</span>
            </td>
            <td>{{ p.minimum_stock }}</td>
            <td v-if="isAdmin()" style="display: flex; gap: 0.4rem;">
              <router-link :to="`/products/${p.id}/edit`" class="btn btn-secondary btn-sm">
                Editar
              </router-link>
              <button class="btn btn-danger btn-sm" @click="askDelete(p)">
                Eliminar
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <ConfirmModal
      :visible="Boolean(productToDelete)"
      title="Eliminar producto"
      :message="`¿Seguro que deseas eliminar '${productToDelete?.name}'?`"
      @cancel="productToDelete = null"
      @confirm="confirmDelete"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import ConfirmModal from '../components/ConfirmModal.vue'
import api, { extractErrorMessage } from '../services/api'
import { isAdmin } from '../services/auth'
import { notify } from '../stores/notifications'

const products = ref([])
const search = ref('')
const productToDelete = ref(null)

const filteredProducts = computed(() => {
  const q = search.value.trim().toLowerCase()
  if (!q) return products.value
  return products.value.filter(
    (p) => p.name.toLowerCase().includes(q) || p.category.toLowerCase().includes(q)
  )
})

async function loadProducts() {
  try {
    const { data } = await api.get('/products')
    products.value = data
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  }
}

function askDelete(product) {
  productToDelete.value = product
}

async function confirmDelete() {
  const target = productToDelete.value
  productToDelete.value = null
  try {
    await api.delete(`/products/${target.id}`)
    notify(`Producto '${target.name}' eliminado correctamente.`)
    await loadProducts()
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  }
}

onMounted(loadProducts)
</script>
