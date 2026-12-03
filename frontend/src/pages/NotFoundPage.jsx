import { Link } from 'react-router'

export default function NotFoundPage() {
  return (
    <div className="py-16 text-center">
      <p className="text-5xl font-bold text-slate-300">404</p>
      <p className="mt-4 text-slate-600">Страница не найдена</p>
      <Link to="/orders" className="mt-6 inline-block font-medium text-indigo-600 hover:underline">
        К списку заказов
      </Link>
    </div>
  )
}
