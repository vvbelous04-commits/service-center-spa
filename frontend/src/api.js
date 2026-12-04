// Запросы к серверному API.
// CSRF-токен приходит от сервера (/api/auth/me, вход, выход) и отправляется
// в заголовке X-CSRF-Token со всеми изменяющими запросами.
let csrfToken = ''

export function setCsrfToken(token) {
  csrfToken = token
}

// Что сделать, если сервер ответил 401 (сессия истекла или сотрудника отключили).
// Обработчик задаёт App: он отправляет пользователя на страницу входа.
let onUnauthorized = null

export function setOnUnauthorized(handler) {
  onUnauthorized = handler
}

// Выполняет запрос и возвращает JSON-ответ.
// При ошибке выбрасывает исключение с текстом ошибки от сервера.
export async function api(method, url, data) {
  const options = {
    method: method,
    headers: { 'X-CSRF-Token': csrfToken },
  }
  if (data !== undefined) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(data)
  }

  let response
  try {
    response = await fetch(url, options)
  } catch {
    throw new Error('Сервер недоступен. Проверьте, что он запущен.')
  }

  const result = await response.json().catch(() => ({}))
  // 401 при входе — это неверный пароль, а не завершённая сессия
  if (response.status === 401 && url !== '/api/auth/login' && onUnauthorized) {
    onUnauthorized()
  }
  if (!response.ok) {
    const error = new Error(result.error || 'Ошибка сервера')
    error.status = response.status
    throw error
  }
  return result
}
