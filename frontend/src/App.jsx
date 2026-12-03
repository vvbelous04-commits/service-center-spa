import { Navigate, Route, Routes } from 'react-router'

import Layout from './components/Layout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import OrdersPage from './pages/OrdersPage.jsx'
import ClientsPage from './pages/ClientsPage.jsx'
import ServicesPage from './pages/ServicesPage.jsx'
import EmployeesPage from './pages/EmployeesPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'

// Маршруты SPA: переходы между экранами без перезагрузки страницы
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route element={<Layout />}>
        <Route index element={<Navigate to="/orders" replace />} />
        <Route path="/orders" element={<OrdersPage />} />
        <Route path="/clients" element={<ClientsPage />} />
        <Route path="/services" element={<ServicesPage />} />
        <Route path="/employees" element={<EmployeesPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
