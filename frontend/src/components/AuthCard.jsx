// Карточка по центру экрана для форм входа и регистрации
export default function AuthCard({ title, children }) {
  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-8 shadow-sm ring-1 ring-slate-200">
        <h1 className="mb-6 text-center text-xl font-semibold text-slate-900">{title}</h1>
        {children}
      </div>
    </div>
  )
}
