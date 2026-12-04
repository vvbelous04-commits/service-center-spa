import { useEffect, useState } from 'react'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import FormField from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'
import { formatPrice } from '../utils.js'

const emptyForm = { id: null, name: '', price: '' }

// Справочник услуг: смотреть могут все, изменять — только администратор
export default function ServicesPage({ user }) {
  const isAdmin = user.role === 'admin'
  const [services, setServices] = useState([])
  const [form, setForm] = useState(emptyForm) // id = null — новая услуга, иначе редактирование
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    loadServices()
  }, [])

  async function loadServices() {
    try {
      setServices(await api('GET', '/api/services'))
    } catch (err) {
      setError(err.message)
    }
  }

  function startEdit(service) {
    setForm({ id: service.id, name: service.name, price: service.price })
    setError('')
    setMessage('')
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    try {
      const data = { name: form.name, price: form.price }
      if (form.id) {
        await api('PUT', '/api/services/' + form.id, data)
        setMessage('Услуга изменена')
      } else {
        await api('POST', '/api/services', data)
        setMessage('Услуга добавлена')
      }
      setForm(emptyForm)
      loadServices()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleDelete(service) {
    if (!window.confirm(`Удалить услугу «${service.name}»?`)) return
    setError('')
    setMessage('')
    try {
      await api('DELETE', '/api/services/' + service.id)
      setMessage('Услуга удалена')
      loadServices()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <PageHeader title="Услуги" />

      <div className="mb-4 space-y-2">
        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>
      </div>

      {/* форма добавления и изменения — только для администратора */}
      {isAdmin && (
        <form onSubmit={handleSubmit}
          className="mb-4 flex flex-wrap items-end gap-3 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
          <div className="min-w-60 flex-1">
            <FormField label={form.id ? 'Изменить услугу' : 'Новая услуга'} value={form.name} required
              maxLength={100} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div className="w-36">
            <FormField label="Цена, ₽" type="number" min="0" step="0.01" value={form.price} required
              onChange={(e) => setForm({ ...form, price: e.target.value })} />
          </div>
          <Button type="submit">{form.id ? 'Сохранить' : 'Добавить'}</Button>
          {form.id && (
            <Button type="button" variant="secondary" onClick={() => setForm(emptyForm)}>Отмена</Button>
          )}
        </form>
      )}

      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
            <tr>
              <th className="px-4 py-3 font-medium">Услуга</th>
              <th className="px-4 py-3 text-right font-medium">Цена</th>
              {isAdmin && <th className="px-4 py-3"></th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {services.map((service) => (
              <tr key={service.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 text-slate-900">{service.name}</td>
                <td className="px-4 py-3 text-right whitespace-nowrap">{formatPrice(service.price)}</td>
                {isAdmin && (
                  <td className="px-4 py-3 text-right whitespace-nowrap">
                    <button onClick={() => startEdit(service)} className="text-indigo-600 hover:underline">
                      Изменить
                    </button>
                    <button onClick={() => handleDelete(service)} className="ml-4 text-red-600 hover:underline">
                      Удалить
                    </button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
