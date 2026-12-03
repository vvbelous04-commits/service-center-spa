import { Link } from 'react-router'

import AuthCard from '../components/AuthCard.jsx'

export default function RegisterPage() {
  return (
    <AuthCard title="Регистрация сотрудника">
      <p className="text-center text-sm text-slate-500">Форма регистрации появится на этапе авторизации.</p>
      <p className="mt-6 text-center text-sm">
        Уже есть учётная запись?{' '}
        <Link to="/login" className="font-medium text-indigo-600 hover:underline">Войти</Link>
      </p>
    </AuthCard>
  )
}
