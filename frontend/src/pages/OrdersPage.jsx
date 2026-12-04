import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import { inputClass } from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'
import Pagination from '../components/Pagination.jsx'
import StatusBadge from '../components/StatusBadge.jsx'
import { formatDate } from '../utils.js'

const emptyFilters = { search: '', status: '', master_id: '', device_type_id: '' }

export default function OrdersPage() {
  const navigate = useNavigate()
  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 1 })
  const [reference, setReference] = useState({ device_types: [], masters: [], statuses: [] })
  const [form, setForm] = useState(emptyFilters)       // что выбрано в панели фильтров
  const [filters, setFilters] = useState(emptyFilters) // по чему фильтруем сейчас
  const [page, setPage] = useState(1)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  // справочники для фильтров загружаем один раз
  useEffect(() => {
    api('GET', '/api/reference').then(setReference).catch((err) => setError(err.message))
  }, [])

  // список заказов — при открытии и при смене фильтров или страницы
  useEffect(() => {
    setLoading(true)
    const params = new URLSearchParams({ ...filters, page: page })
    api('GET', '/api/orders?' + params)
      .then((result) => {
        setData(result)
        setError('')
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [filters, page])

  function change(field, value) {
    setForm({ ...form, [field]: value })
  }

  function applyFilters(event) {
    event.preventDefault()
    setPage(1)
    setFilters({ ...form, search: form.search.trim() })
  }

  function resetFilters() {
    setForm(emptyFilters)
    setFilters(emptyFilters)
    setPage(1)
  }

  return (
    <>
      <PageHeader title="Заказы">
        <Button onClick={() => navigate('/orders/new')}>Новый заказ</Button>
      </PageHeader>

      {/* панель поиска и фильтров */}
      <form onSubmit={applyFilters}
        className="mb-4 grid gap-2 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200 sm:grid-cols-2 lg:grid-cols-5">
        <input value={form.search} onChange={(e) => change('search', e.target.value)}
          placeholder="№ заказа, клиент, телефон, модель" className={inputClass + ' lg:col-span-2'} />
        <select value={form.status} onChange={(e) => change('status', e.target.value)} className={inputClass}>
          <option value="">Все статусы</option>
          {reference.statuses.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={form.master_id} onChange={(e) => change('master_id', e.target.value)} className={inputClass}>
          <option value="">Все мастера</option>
          {reference.masters.map((m) => <option key={m.id} value={m.id}>{m.full_name}</option>)}
        </select>
        <select value={form.device_type_id} onChange={(e) => change('device_type_id', e.target.value)}
          className={inputClass}>
          <option value="">Все устройства</option>
          {reference.device_types.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
        <div className="flex gap-2 sm:col-span-2 lg:col-span-5">
          <Button type="submit">Найти</Button>
          <Button type="button" variant="secondary" onClick={resetFilters}>Сбросить</Button>
        </div>
      </form>

      <div className="mb-4"><Alert>{error}</Alert></div>

      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
            <tr>
              <th className="px-4 py-3 font-medium">№</th>
              <th className="px-4 py-3 font-medium">Принят</th>
              <th className="px-4 py-3 font-medium">Клиент</th>
              <th className="px-4 py-3 font-medium">Устройство</th>
              <th className="px-4 py-3 font-medium">Мастер</th>
              <th className="px-4 py-3 font-medium">Статус</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data.items.map((order) => (
              <tr key={order.id} onClick={() => navigate('/orders/' + order.id)}
                className="cursor-pointer hover:bg-slate-50">
                <td className="px-4 py-3 font-medium">
                  <Link to={'/orders/' + order.id} className="text-indigo-600 hover:underline">{order.id}</Link>
                </td>
                <td className="px-4 py-3 whitespace-nowrap">{formatDate(order.created_at)}</td>
                <td className="px-4 py-3">
                  <div className="font-medium text-slate-900">{order.client_name}</div>
                  <div className="text-slate-500">{order.client_phone}</div>
                </td>
                <td className="px-4 py-3">
                  <div>{order.device_model}</div>
                  <div className="text-slate-500">{order.device_type}</div>
                </td>
                <td className="px-4 py-3">{order.master_name || '—'}</td>
                <td className="px-4 py-3"><StatusBadge status={order.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
        {!loading && data.items.length === 0 && (
          <p className="p-6 text-center text-slate-500">Заказы не найдены</p>
        )}
      </div>

      <p className="mt-3 text-sm text-slate-500">Найдено: {data.total}</p>
      <Pagination page={data.page} pages={data.pages} onChange={setPage} />
    </>
  )
}
