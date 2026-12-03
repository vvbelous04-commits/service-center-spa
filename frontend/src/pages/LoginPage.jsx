import { Link } from 'react-router'

import AuthCard from '../components/AuthCard.jsx'

export default function LoginPage() {
  return (
    <AuthCard title="Вход в систему">
      <p className="text-center text-sm text-slate-500">Форма входа появится на этапе авторизации.</p>
      <p className="mt-6 text-center text-sm">
        Нет учётной записи?{' '}
        <Link to="/register" className="font-medium text-indigo-600 hover:underline">Регистрация</Link>
      </p>
    </AuthCard>
  )
}
