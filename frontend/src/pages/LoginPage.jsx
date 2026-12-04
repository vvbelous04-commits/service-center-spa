import { useState } from 'react'
import { Link, Navigate } from 'react-router'

import { api, setCsrfToken } from '../api.js'
import Alert from '../components/Alert.jsx'
import AuthCard from '../components/AuthCard.jsx'
import Button from '../components/Button.jsx'
import FormField from '../components/FormField.jsx'

export default function LoginPage({ user, setUser }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // уже вошёл — сразу к заказам
  if (user) return <Navigate to="/orders" replace />

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      const result = await api('POST', '/api/auth/login', { email, password })
      setCsrfToken(result.csrf_token)
      setUser(result.user)
    } catch (err) {
      setError(err.message)
    }
    setLoading(false)
  }

  return (
    <AuthCard title="Вход в систему">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Alert>{error}</Alert>
        <FormField label="Email" type="email" value={email} required
          onChange={(e) => setEmail(e.target.value)} />
        <FormField label="Пароль" type="password" value={password} required
          onChange={(e) => setPassword(e.target.value)} />
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? 'Вход...' : 'Войти'}
        </Button>
      </form>
      <p className="mt-6 text-center text-sm">
        Нет учётной записи?{' '}
        <Link to="/register" className="font-medium text-indigo-600 hover:underline">Регистрация</Link>
      </p>
    </AuthCard>
  )
}
