<template>
  <div style="max-width: 600px;">
    <div class="page-header">
      <h2 class="page-title">Registrar Entrada o Salida</h2>
      <router-link to="/movements" class="btn btn-secondary">Ver Historial</router-link>
    </div>

    <div class="card">
      <form @submit.prevent="submitMovement">
        <div class="form-group">
          <label class="form-label">Producto *</label>
          <select v-model.number="form.product_id" class="form-control" required>
            <option disabled :value="0">Selecciona un producto...</option>
            <option v-for="p in products" :key="p.id" :value="p.id">
              {{ p.name }} (Stock actual: {{ p.stock }})
            </option>
          </select>
        </div>

        <div class="form-group">
          <label class="form-label">Tipo de operación *</label>
          <select v-model="form.movement_type" class="form-control" required>
            <option value="ENTRADA">ENTRADA (Sumar stock)</option>
            <option value="SALIDA">SALIDA (Descontar stock)</option>
          </select>
        </div>

        <div class="form-group">
          <label class="form-label">Cantidad *</label>
          <input
            v-model.number="form.quantity"
            type="number"
            min="1"
            class="form-control"
            required
          />
        </div>

        <div class="form-group">
          <label class="form-label">Observación</label>
          <textarea
            v-model="form.observation"
            class="form-control"
            rows="2"
            maxlength="500"
            placeholder="Ej. Compra a proveedor, despacho a cliente..."
          />
        </div>

        <button type="submit" class="btn btn-primary" :disabled="saving || form.product_id === 0">
          {{ saving ? 'Procesando transacción...' : 'Registrar movimiento' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { extractErrorMessage } from '../services/api'
import { notify } from '../stores/notifications'

const router = useRouter()
const products = ref([])
const saving = ref(false)

const form = reactive({
  product_id: 0,
  movement_type: 'ENTRADA',
  quantity: 1,
  observation: '',
})

async function loadProducts() {
  try {
    const { data } = await api.get('/products')
    products.value = data
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  }
}

async function submitMovement() {
  saving.value = true
  try {
    const { data } = await api.post('/movements', form)
    notify(`${data.movement_type} de ${data.quantity}u en '${data.product_name}' registrada.`)
    router.push('/movements')
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  } finally {
    saving.value = false
  }
}

onMounted(loadProducts)
</script>
