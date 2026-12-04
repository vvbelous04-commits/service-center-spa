import { useState } from 'react'
import { NavLink, Outlet } from 'react-router'

import { api, setCsrfToken } from '../api.js'

const menu = [
  { to: '/orders', label: 'Заказы' },
  { to: '/clients', label: 'Клиенты' },
  { to: '/services', label: 'Услуги' },
  { to: '/employees', label: 'Сотрудники', adminOnly: true },
]

// Каркас рабочих экранов: боковое меню (на телефоне — выпадающее по кнопке) и область контента
export default function Layout({ user, setUser }) {
  const [menuOpen, setMenuOpen] = useState(false)

  // пункты меню, доступные роли текущего пользователя
  const items = menu.filter((item) => !item.adminOnly || user.role === 'admin')

  async function logout() {
    try {
      const result = await api('POST', '/api/auth/logout')
      setCsrfToken(result.csrf_token)
    } catch {
      // даже если сервер недоступен, на клиенте выходим
    }
    setUser(null)
  }

  const linkClass = ({ isActive }) =>
    'block rounded-lg px-3 py-2 text-sm font-medium transition-colors ' +
    (isActive ? 'bg-indigo-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white')

  return (
    <div className="min-h-screen md:flex">
      {/* шапка для мобильных: название и кнопка меню */}
      <header className="flex items-center justify-between bg-slate-900 px-4 py-3 text-white md:hidden">
        <span className="font-semibold">Сервисный центр</span>
        <button
          type="button"
          onClick={() => setMenuOpen(!menuOpen)}
          className="rounded-lg p-2 hover:bg-slate-800"
          aria-label="Меню"
        >
          <svg className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
      </header>

      <aside
        className={
          (menuOpen ? 'block' : 'hidden') +
          ' bg-slate-900 px-4 pb-4 md:flex md:w-60 md:shrink-0 md:flex-col md:pt-6'
        }
      >
        <div className="mb-6 hidden px-3 text-lg font-semibold text-white md:block">
          Сервисный центр
        </div>
        <nav className="space-y-1">
          {items.map((item) => (
            <NavLink key={item.to} to={item.to} className={linkClass} onClick={() => setMenuOpen(false)}>
              {item.label}
            </NavLink>
          ))}
        </nav>

        {/* кто вошёл и кнопка выхода — внизу меню */}
        <div className="mt-6 border-t border-slate-700 px-3 pt-4 md:mt-auto">
          <p className="text-sm font-medium text-white">{user.full_name}</p>
          <p className="text-xs text-slate-400">
            {user.role === 'admin' ? 'Администратор' : 'Сотрудник'}
          </p>
          <button
            type="button"
            onClick={logout}
            className="mt-3 text-sm text-slate-300 hover:text-white"
          >
            Выйти
          </button>
        </div>
      </aside>

      <main className="flex-1 p-4 md:p-8">
        <Outlet />
      </main>
    </div>
  )
}
