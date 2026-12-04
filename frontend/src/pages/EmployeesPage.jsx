import { useEffect, useState } from 'react'

import { api } from '../api.js'
import Alert from '../components/Alert.jsx'
import Button from '../components/Button.jsx'
import { inputClass } from '../components/FormField.jsx'
import PageHeader from '../components/PageHeader.jsx'
import { formatDate } from '../utils.js'

// Раздел «Сотрудники» (только администратор): активация новых и отключение сотрудников
export default function EmployeesPage() {
  const [users, setUsers] = useState([])
  const [searchText, setSearchText] = useState('')
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    loadUsers()
  }, [search])

  async function loadUsers() {
    try {
      setUsers(await api('GET', '/api/users?' + new URLSearchParams({ search: search })))
    } catch (err) {
      setError(err.message)
    }
  }

  function handleSearch(event) {
    event.preventDefault()
    setSearch(searchText.trim())
  }

  async function setActive(user, isActive) {
    if (!isActive && !window.confirm(`Отключить сотрудника «${user.full_name}»? Он сразу потеряет доступ.`)) return
    setError('')
    setMessage('')
    try {
      await api('PUT', `/api/users/${user.id}/active`, { is_active: isActive })
      setMessage(isActive ? `Сотрудник «${user.full_name}» активирован` : `Сотрудник «${user.full_name}» отключён`)
      loadUsers()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <PageHeader title="Сотрудники" />

      <form onSubmit={handleSearch} className="mb-4 flex gap-2">
        <input value={searchText} onChange={(e) => setSearchText(e.target.value)}
          placeholder="Поиск по ФИО или email" className={inputClass + ' max-w-md'} />
        <Button type="submit" variant="secondary">Найти</Button>
      </form>

      <div className="mb-4 space-y-2">
        <Alert>{error}</Alert>
        <Alert type="success">{message}</Alert>
      </div>

      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-slate-500">
            <tr>
              <th className="px-4 py-3 font-medium">ФИО</th>
              <th className="px-4 py-3 font-medium">Email</th>
              <th className="px-4 py-3 font-medium">Роль</th>
              <th className="px-4 py-3 font-medium">Зарегистрирован</th>
              <th className="px-4 py-3 font-medium">Доступ</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {users.map((user) => (
              <tr key={user.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 font-medium text-slate-900">{user.full_name}</td>
                <td className="px-4 py-3">{user.email}</td>
                <td className="px-4 py-3">{user.role === 'admin' ? 'Администратор' : 'Сотрудник'}</td>
                <td className="px-4 py-3 whitespace-nowrap">{formatDate(user.created_at)}</td>
                <td className="px-4 py-3">
                  {user.is_active ? (
                    <span className="rounded-full bg-green-100 px-2.5 py-0.5 text-xs font-medium text-green-800">активен</span>
                  ) : (
                    <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-medium whitespace-nowrap text-amber-800">не активен</span>
                  )}
                </td>
                <td className="px-4 py-3 text-right whitespace-nowrap">
                  {/* учётную запись администратора отключить нельзя */}
                  {user.role !== 'admin' && (user.is_active ? (
                    <button onClick={() => setActive(user, false)} className="text-red-600 hover:underline">
                      Отключить
                    </button>
                  ) : (
                    <button onClick={() => setActive(user, true)} className="text-indigo-600 hover:underline">
                      Активировать
                    </button>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {users.length === 0 && <p className="p-6 text-center text-slate-500">Сотрудники не найдены</p>}
      </div>
    </>
  )
}
