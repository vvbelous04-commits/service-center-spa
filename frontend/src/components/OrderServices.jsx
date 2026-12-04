import { useEffect, useState } from 'react'

import { api } from '../api.js'
import { formatPrice } from '../utils.js'
import Alert from './Alert.jsx'
import Button from './Button.jsx'
import { inputClass } from './FormField.jsx'

// Блок «Услуги» в карточке заказа: список выполненных работ, добавление и удаление
export default function OrderServices({ orderId, initialServices }) {
  const [items, setItems] = useState(initialServices) // услуги этого заказа
  const [catalog, setCatalog] = useState([])          // справочник услуг для выбора
  const [serviceId, setServiceId] = useState('')
  const [quantity, setQuantity] = useState(1)
  const [error, setError] = useState('')

  useEffect(() => {
    api('GET', '/api/services').then(setCatalog).catch((err) => setError(err.message))
  }, [])

  async function addService(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await api('POST', `/api/orders/${orderId}/services`, {
        service_id: serviceId,
        quantity: quantity,
      })
      setItems(result)
      setServiceId('')
      setQuantity(1)
    } catch (err) {
      setError(err.message)
    }
  }

  async function removeService(item) {
    if (!window.confirm(`Убрать из заказа «${item.name}»?`)) return
    setError('')
    try {
      setItems(await api('DELETE', `/api/orders/${orderId}/services/${item.service_id}`))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <h2 className="mb-3 font-semibold text-slate-900">Услуги</h2>
      <div className="mb-3"><Alert>{error}</Alert></div>

      {items.length === 0 ? (
        <p className="mb-4 text-sm text-slate-500">Услуги ещё не добавлены</p>
      ) : (
        <div className="mb-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 text-slate-500">
              <tr>
                <th className="py-2 pr-4 font-medium">Услуга</th>
                <th className="py-2 pr-4 text-right font-medium">Кол-во</th>
                <th className="py-2 pr-4 text-right font-medium">Цена</th>
                <th className="py-2"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {items.map((item) => (
                <tr key={item.service_id}>
                  <td className="py-2 pr-4">{item.name}</td>
                  <td className="py-2 pr-4 text-right">{item.quantity}</td>
                  <td className="py-2 pr-4 text-right whitespace-nowrap">{formatPrice(item.price)}</td>
                  <td className="py-2 text-right">
                    <button onClick={() => removeService(item)} className="text-red-600 hover:underline">
                      Убрать
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* добавление услуги из справочника */}
      <form onSubmit={addService} className="flex flex-wrap gap-2">
        <select value={serviceId} onChange={(e) => setServiceId(e.target.value)} required
          className={inputClass + ' min-w-56 flex-1'}>
          <option value="">— выберите услугу —</option>
          {catalog.map((s) => (
            <option key={s.id} value={s.id}>{s.name} — {formatPrice(s.price)}</option>
          ))}
        </select>
        <input type="number" min="1" max="100" value={quantity} required
          onChange={(e) => setQuantity(e.target.value)} className={inputClass + ' w-20'} />
        <Button type="submit">Добавить</Button>
      </form>
    </div>
  )
}
