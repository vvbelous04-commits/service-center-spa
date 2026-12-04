import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import PageHeader from '../components/PageHeader.jsx'
import Pagination from '../components/Pagination.jsx'

export default function ClientsPage({ user }) {
  const navigate = useNavigate()
  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 1 })
  const [searchText, setSearchText] = useState('') // что введено в поле поиска
  const [search, setSearch] = useState('')         // по чему ищем сейчас
  const [page, setPage] = useState(1)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  // загружаем список при открытии и при смене поиска или страницы
  useEffect(() => {
    loadClients()
  }, [search, page])

  async function loadClients() {
    setLoading(true)
    try {
      const params = new URLSearchParams({ search: search, page: page })
      setData(await api('GET', '/api/clients?' + params))
      setError('')
    } catch (err) {
      setError(err.message)
    }
    setLoading(false)
  }

  function handleSearch(event) {
    event.preventDefault()
    setPage(1)
    setSearch(searchText.trim())
  }

  async function handleDelete(client) {
    if (!window.confirm(`Удалить клиента «${client.full_name}»?`)) return
    try {
      await api('DELETE', '/api/clients/' + client.id)
      loadClients()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <PageHeader title="Клиенты">
        <Button onClick={() => navigate('/clients/new')}>Новый клиент</Button>
      </PageHeader>

      <form onSubmit={handleSearch} className="mb-4 flex gap-2">
        <input
          value={searchText}
          onChange={(e) => setSearchText(e.target.value)}
          placeholder="Поиск по ФИО или телефону"
          className="w-full max-w-md rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 focus:outline-none"
        />
        <Button type="submit" variant="secondary">Найти</Button>
      </form>

      <div className="mb-4"><Alert>{error}</Alert></div>

      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
            <tr>
              <th className="px-4 py-3 font-medium">ФИО</th>
              <th className="px-4 py-3 font-medium">Телефон</th>
              <th className="px-4 py-3 font-medium">Email</th>
              <th className="px-4 py-3 font-medium">Заказов</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {data.items.map((client) => (
              <tr key={client.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 font-medium text-slate-900">{client.full_name}</td>
                <td className="px-4 py-3 whitespace-nowrap">{client.phone}</td>
                <td className="px-4 py-3">{client.email || '—'}</td>
                <td className="px-4 py-3">{client.orders_count}</td>
                <td className="px-4 py-3 text-right whitespace-nowrap">
                  <Link to={`/clients/${client.id}/edit`} className="text-indigo-600 hover:underline">
                    Изменить
                  </Link>
                  {/* удалять клиентов может только администратор */}
                  {user.role === 'admin' && (
                    <button onClick={() => handleDelete(client)} className="ml-4 text-red-600 hover:underline">
                      Удалить
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!loading && data.items.length === 0 && (
          <p className="p-6 text-center text-slate-500">Клиенты не найдены</p>
        )}
      </div>

      <p className="mt-3 text-sm text-slate-500">Найдено: {data.total}</p>
      <Pagination page={data.page} pages={data.pages} onChange={setPage} />
    </>
  )
}
