import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import FormField from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'

// Форма клиента: /clients/new — создание, /clients/:id/edit — редактирование
export default function ClientFormPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', phone: '', email: '' })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  // при редактировании загружаем данные клиента
  useEffect(() => {
    if (!id) return
    api('GET', '/api/clients/' + id)
      .then((client) => setForm({
        full_name: client.full_name,
        phone: client.phone,
        email: client.email || '',
      }))
      .catch((err) => setError(err.message))
  }, [id])

  function change(field, value) {
    setForm({ ...form, [field]: value })
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSaving(true)
    try {
      if (id) {
        await api('PUT', '/api/clients/' + id, form)
      } else {
        await api('POST', '/api/clients', form)
      }
      navigate('/clients')
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <>
      <PageHeader title={id ? 'Редактирование клиента' : 'Новый клиент'} />
      <form onSubmit={handleSubmit}
        className="max-w-lg space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <Alert>{error}</Alert>
        <FormField label="ФИО *" value={form.full_name} required maxLength={100}
          onChange={(e) => change('full_name', e.target.value)} />
        <FormField label="Телефон *" value={form.phone} required placeholder="+79161234567"
          onChange={(e) => change('phone', e.target.value)} />
        <FormField label="Email" type="email" value={form.email} maxLength={100}
          onChange={(e) => change('email', e.target.value)} />
        <div className="flex gap-2 pt-2">
          <Button type="submit" disabled={saving}>{saving ? 'Сохранение...' : 'Сохранить'}</Button>
          <Button type="button" variant="secondary" onClick={() => navigate('/clients')}>Отмена</Button>
        </div>
      </form>
    </>
  )
}
