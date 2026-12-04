import { useEffect, useState } from 'react'
import { Navigate, Route, Routes } from 'react-router'

import { api, setCsrfToken, setOnUnauthorized } from './api.js'
import Layout from './components/Layout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import OrdersPage from './pages/OrdersPage.jsx'
import OrderPage from './pages/OrderPage.jsx'
import OrderFormPage from './pages/OrderFormPage.jsx'
import ClientsPage from './pages/ClientsPage.jsx'
import ClientFormPage from './pages/ClientFormPage.jsx'
import ServicesPage from './pages/ServicesPage.jsx'
import EmployeesPage from './pages/EmployeesPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'

// Маршруты SPA: переходы между экранами без перезагрузки страницы
export default function App() {
  // текущий пользователь: undefined — ещё загружается, null — гость
  const [user, setUser] = useState(undefined)

  // при открытии приложения узнаём, вошёл ли пользователь, и получаем CSRF-токен
  useEffect(() => {
    api('GET', '/api/auth/me')
      .then((result) => {
        setCsrfToken(result.csrf_token)
        setUser(result.user)
      })
      .catch(() => setUser(null))

    // сессия завершилась во время работы: получаем новый CSRF-токен и переходим на страницу входа
    setOnUnauthorized(() => {
      api('GET', '/api/auth/me')
        .then((result) => setCsrfToken(result.csrf_token))
        .catch(() => {})
        .finally(() => setUser(null))
    })
  }, [])

  if (user === undefined) {
    return <p className="p-8 text-center text-slate-500">Загрузка...</p>
  }

  const isAdmin = user && user.role === 'admin'

  return (
    <Routes>
      <Route path="/login" element={<LoginPage user={user} setUser={setUser} />} />
      <Route path="/register" element={<RegisterPage user={user} />} />

      {/* рабочие разделы доступны только после входа */}
      <Route element={user ? <Layout user={user} setUser={setUser} /> : <Navigate to="/login" replace />}>
        <Route index element={<Navigate to="/orders" replace />} />
        <Route path="/orders" element={<OrdersPage />} />
        <Route path="/orders/new" element={<OrderFormPage />} />
        <Route path="/orders/:id" element={<OrderPage user={user} />} />
        <Route path="/orders/:id/edit" element={<OrderFormPage />} />
        <Route path="/clients" element={<ClientsPage user={user} />} />
        <Route path="/clients/new" element={<ClientFormPage />} />
        <Route path="/clients/:id/edit" element={<ClientFormPage />} />
        <Route path="/services" element={<ServicesPage user={user} />} />
        {/* раздел «Сотрудники» — только администратору */}
        <Route path="/employees" element={isAdmin ? <EmployeesPage /> : <Navigate to="/orders" replace />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
