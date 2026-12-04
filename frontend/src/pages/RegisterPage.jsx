import { useState } from 'react'
import { Link, Navigate } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import AuthCard from '../components/AuthCard.jsx'
import Button from '../components/Button.jsx'
import FormField from '../components/FormField.jsx'

export default function RegisterPage({ user }) {
  const [form, setForm] = useState({ full_name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [done, setDone] = useState(false)
  const [loading, setLoading] = useState(false)

  if (user) return <Navigate to="/orders" replace />

  function change(field, value) {
    setForm({ ...form, [field]: value })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api('POST', '/api/auth/register', form)
      setDone(true)
    } catch (err) {
      setError(err.message)
    }
    setLoading(false)
  }

  if (done) {
    return (
      <AuthCard title="Регистрация сотрудника">
        <Alert type="success">
          Регистрация выполнена. Войти можно после активации учётной записи администратором.
        </Alert>
        <Link to="/login" className="mt-6 block text-center text-sm font-medium text-indigo-600 hover:underline">
          Ко входу
        </Link>
      </AuthCard>
    )
  }

  return (
    <AuthCard title="Регистрация сотрудника">
      <form onSubmit={handleSubmit} className="space-y-4">
        <Alert>{error}</Alert>
        <FormField label="ФИО" value={form.full_name} required maxLength={100}
          onChange={(e) => change('full_name', e.target.value)} />
        <FormField label="Email" type="email" value={form.email} required maxLength={100}
          onChange={(e) => change('email', e.target.value)} />
        <FormField label="Пароль (не короче 6 символов)" type="password" value={form.password}
          required minLength={6} onChange={(e) => change('password', e.target.value)} />
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? 'Отправка...' : 'Зарегистрироваться'}
        </Button>
      </form>
      <p className="mt-6 text-center text-sm">
        Уже есть учётная запись?{' '}
        <Link to="/login" className="font-medium text-indigo-600 hover:underline">Войти</Link>
      </p>
    </AuthCard>
  )
}
