<template>
  <div style="max-width: 640px;">
    <div class="page-header">
      <h2 class="page-title">{{ isEdit ? 'Editar Producto' : 'Registrar Producto' }}</h2>
      <router-link to="/products" class="btn btn-secondary">Volver</router-link>
    </div>

    <div class="card">
      <form @submit.prevent="submitForm">
        <div class="form-group">
          <label class="form-label">Nombre *</label>
          <input v-model="form.name" type="text" class="form-control" required maxlength="150" />
        </div>

        <div class="form-group">
          <label class="form-label">Descripción</label>
          <textarea v-model="form.description" class="form-control" rows="2" maxlength="1000" />
        </div>

        <div class="form-group">
          <label class="form-label">Categoría *</label>
          <input v-model="form.category" type="text" class="form-control" required maxlength="100" />
        </div>

        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.75rem;">
          <div class="form-group">
            <label class="form-label">Precio ($) *</label>
            <input
              v-model.number="form.price"
              type="number"
              step="0.01"
              min="0.01"
              class="form-control"
              required
            />
          </div>

          <div class="form-group">
            <label class="form-label">Stock actual *</label>
            <input v-model.number="form.stock" type="number" min="0" class="form-control" required />
          </div>

          <div class="form-group">
            <label class="form-label">Stock mínimo *</label>
            <input
              v-model.number="form.minimum_stock"
              type="number"
              min="0"
              class="form-control"
              required
            />
          </div>
        </div>

        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? 'Guardando...' : isEdit ? 'Actualizar producto' : 'Registrar producto' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api, { extractErrorMessage } from '../services/api'
import { notify } from '../stores/notifications'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => Boolean(route.params.id))
const saving = ref(false)

const form = reactive({
  name: '',
  description: '',
  category: '',
  price: 1.0,
  stock: 0,
  minimum_stock: 5,
})

onMounted(async () => {
  if (isEdit.value) {
    try {
      const { data } = await api.get(`/products/${route.params.id}`)
      form.name = data.name
      form.description = data.description || ''
      form.category = data.category
      form.price = Number(data.price)
      form.stock = data.stock
      form.minimum_stock = data.minimum_stock
    } catch (err) {
      notify(extractErrorMessage(err), 'error')
      router.push('/products')
    }
  }
})

async function submitForm() {
  saving.value = true
  try {
    if (isEdit.value) {
      await api.put(`/products/${route.params.id}`, form)
      notify('Producto actualizado correctamente.')
    } else {
      await api.post('/products', form)
      notify('Producto registrado correctamente.')
    }
    router.push('/products')
  } catch (err) {
    notify(extractErrorMessage(err), 'error')
  } finally {
    saving.value = false
  }
}
</script>
