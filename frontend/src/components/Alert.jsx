// Сообщение для пользователя: error — ошибка (красное), success — успех (зелёное)
export default function Alert({ type = 'error', children }) {
  if (!children) return null
  const colors =
    type === 'success'
      ? 'bg-green-50 text-green-800 ring-green-200'
      : 'bg-red-50 text-red-800 ring-red-200'
  return <div className={'rounded-lg px-4 py-3 text-sm ring-1 ' + colors}>{children}</div>
}
