// Дата и время из ответа сервера в виде «03.12.2026, 14:20»
export function formatDate(value) {
  if (!value) return ''
  return new Date(value).toLocaleString('ru-RU', {
    day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit',
  })
}

// Цена в рублях: «4 500 ₽»
export function formatPrice(value) {
  return Number(value).toLocaleString('ru-RU') + ' ₽'
}
