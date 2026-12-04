import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import OrderServices from '../components/OrderServices.jsx'
import { inputClass } from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'
import StatusBadge from '../components/StatusBadge.jsx'
import { formatDate } from '../utils.js'

const STATUSES = ['принят', 'диагностика', 'в ремонте', 'готов', 'выдан', 'отменён']

// Строка «название: значение» в карточке
function Info({ label, children }) {
  return (
    <div>
      <dt className="text-sm text-slate-500">{label}</dt>
      <dd className="mt-0.5 text-slate-900">{children}</dd>
    </div>
  )
}

// Карточка заказа: /orders/:id
export default function OrderPage({ user }) {
  const { id } = useParams()
  const navigate = useNavigate()
  const [order, setOrder] = useState(null)
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    api('GET', '/api/orders/' + id)
      .then((result) => {
        setOrder(result)
        setStatus(result.status)
      })
      .catch((err) => setError(err.message))
  }, [id])

  async function saveStatus() {
    setError('')
    setMessage('')
    try {
      const result = await api('PUT', `/api/orders/${id}/status`, { status })
      setOrder(result)
      setMessage('Статус изменён')
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleDelete() {
    if (!window.confirm(`Удалить заказ № ${id}? Это действие нельзя отменить.`)) return
    try {
      await api('DELETE', '/api/orders/' + id)
      navigate('/orders')
    } catch (err) {
      setError(err.message)
    }
  }

  if (!order) {
    return error ? <Alert>{error}</Alert> : <p className="text-slate-500">Загрузка...</p>
  }

  return (
    <>
      <PageHeader title={'Заказ № ' + order.id}>
        <Button variant="secondary" onClick={() => navigate(`/orders/${id}/edit`)}>Изменить</Button>
        {/* удалять заказы может только администратор */}
        {user.role === 'admin' && <Button variant="danger" onClick={handleDelete}>Удалить</Button>}
      </PageHeader>

      <div className="mb-4 space-y-2">
        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200 lg:col-span-2">
          <dl className="grid gap-4 sm:grid-cols-2">
            <Info label="Клиент">
              {order.client_name}
              <div className="text-sm text-slate-500">{order.client_phone}</div>
            </Info>
            <Info label="Устройство">
              {order.device_model}
              <div className="text-sm text-slate-500">{order.device_type}</div>
            </Info>
            <Info label="Мастер">{order.master_name || 'не назначен'}</Info>
            <Info label="Статус"><StatusBadge status={order.status} /></Info>
            <Info label="Принят">{formatDate(order.created_at)}</Info>
            <Info label="Изменён">{formatDate(order.updated_at)}</Info>
            <div className="sm:col-span-2">
              <Info label="Неисправность">
                <p className="whitespace-pre-line">{order.problem}</p>
              </Info>
            </div>
          </dl>
        </div>

        {/* быстрая смена статуса */}
        <div className="h-fit rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
          <h2 className="mb-3 font-semibold text-slate-900">Смена статуса</h2>
          <select value={status} onChange={(e) => setStatus(e.target.value)} className={inputClass}>
            {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
          <Button className="mt-3 w-full" onClick={saveStatus} disabled={status === order.status}>
            Сохранить статус
          </Button>
        </div>

        <div className="lg:col-span-2">
          <OrderServices orderId={order.id} initialServices={order.services} />
        </div>
      </div>
    </>
  )
}
