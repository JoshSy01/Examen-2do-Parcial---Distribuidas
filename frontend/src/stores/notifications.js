/**
 * Store reactivo simple para notificaciones tipo toast (éxito y error).
 */
import { reactive } from 'vue'

export const notificationState = reactive({
  items: [],
})

let nextId = 1

export function notify(message, type = 'success') {
  const id = nextId++
  notificationState.items.push({ id, message, type })
  setTimeout(() => {
    dismissNotification(id)
  }, 4500)
}

export function dismissNotification(id) {
  const idx = notificationState.items.findIndex((item) => item.id === id)
  if (idx !== -1) {
    notificationState.items.splice(idx, 1)
  }
}
