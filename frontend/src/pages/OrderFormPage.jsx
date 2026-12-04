import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import FormField, { inputClass } from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'
import SelectField from '../components/SelectField.jsx'

// Форма заказа: /orders/new — приём устройства, /orders/:id/edit — редактирование
export default function OrderFormPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    client_id: '', device_type_id: '', master_id: '', device_model: '', problem: '', status: 'принят',
  })
  const [reference, setReference] = useState({ device_types: [], masters: [], statuses: [] })
  const [currentMaster, setCurrentMaster] = useState(null) // мастер, уже назначенный заказу
  const [clientSearch, setClientSearch] = useState('')
  const [clientOptions, setClientOptions] = useState([]) // найденные клиенты для выбора
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api('GET', '/api/reference').then(setReference).catch((err) => setError(err.message))

    // при редактировании загружаем заказ; его клиент — единственный вариант в списке
    if (id) {
      api('GET', '/api/orders/' + id)
        .then((order) => {
          setForm({
            client_id: order.client_id,
            device_type_id: order.device_type_id,
            master_id: order.master_id || '',
            device_model: order.device_model,
            problem: order.problem,
            status: order.status,
          })
          setClientOptions([{ id: order.client_id, full_name: order.client_name, phone: order.client_phone }])
          if (order.master_id) {
            setCurrentMaster({ id: order.master_id, full_name: order.master_name })
          }
        })
        .catch((err) => setError(err.message))
    }
  }, [id])

  function change(field, value) {
    setForm({ ...form, [field]: value })
  }

  async function findClients() {
    try {
      const params = new URLSearchParams({ search: clientSearch.trim() })
      const result = await api('GET', '/api/clients?' + params)
      setClientOptions(result.items)
      // если найден ровно один клиент — сразу выбираем его
      change('client_id', result.items.length === 1 ? result.items[0].id : '')
      if (result.items.length === 0) setError('Клиент не найден. Создайте нового клиента.')
      else setError('')
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSaving(true)
    try {
      const order = id
        ? await api('PUT', '/api/orders/' + id, form)
        : await api('POST', '/api/orders', form)
      navigate('/orders/' + order.id)
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  // список мастеров; если мастера заказа отключили, он всё равно остаётся в списке
  let masters = reference.masters
  if (currentMaster && !masters.some((m) => m.id === currentMaster.id)) {
    masters = [...masters, currentMaster]
  }

  return (
    <>
      <PageHeader title={id ? 'Редактирование заказа № ' + id : 'Новый заказ'} />
      <form onSubmit={handleSubmit}
        className="max-w-2xl space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <Alert>{error}</Alert>

        {/* выбор клиента: поиск по ФИО или телефону */}
        <div>
          <span className="mb-1 block text-sm font-medium text-slate-700">Клиент *</span>
          <div className="flex gap-2">
            <input value={clientSearch} onChange={(e) => setClientSearch(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); findClients() } }}
              placeholder="ФИО или телефон" className={inputClass} />
            <Button type="button" variant="secondary" onClick={findClients}>Найти</Button>
          </div>
          <select value={form.client_id} onChange={(e) => change('client_id', e.target.value)}
            required className={inputClass + ' mt-2'}>
            <option value="">— выберите клиента —</option>
            {clientOptions.map((c) => (
              <option key={c.id} value={c.id}>{c.full_name}, {c.phone}</option>
            ))}
          </select>
          <Link to="/clients/new" className="mt-1 inline-block text-sm text-indigo-600 hover:underline">
            + Новый клиент
          </Link>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <SelectField label="Тип устройства *" value={form.device_type_id} required placeholder="— выберите —"
            options={reference.device_types.map((d) => ({ value: d.id, label: d.name }))}
            onChange={(e) => change('device_type_id', e.target.value)} />
          <FormField label="Модель *" value={form.device_model} required maxLength={100}
            onChange={(e) => change('device_model', e.target.value)} />
        </div>

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-700">Неисправность *</span>
          <textarea value={form.problem} required rows={3} className={inputClass}
            onChange={(e) => change('problem', e.target.value)} />
        </label>

        <div className="grid gap-4 sm:grid-cols-2">
          <SelectField label="Мастер" value={form.master_id} placeholder="не назначен"
            options={masters.map((m) => ({ value: m.id, label: m.full_name }))}
            onChange={(e) => change('master_id', e.target.value)} />
          {/* статус меняется при редактировании; новый заказ всегда «принят» */}
          {id && (
            <SelectField label="Статус" value={form.status}
              options={reference.statuses.map((s) => ({ value: s, label: s }))}
              onChange={(e) => change('status', e.target.value)} />
          )}
        </div>

        <div className="flex gap-2 pt-2">
          <Button type="submit" disabled={saving}>{saving ? 'Сохранение...' : 'Сохранить'}</Button>
          <Button type="button" variant="secondary" onClick={() => navigate(id ? '/orders/' + id : '/orders')}>
            Отмена
          </Button>
        </div>
      </form>
    </>
  )
}
