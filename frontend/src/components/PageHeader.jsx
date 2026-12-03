// Заголовок экрана; справа — кнопки действий (например, «Новый заказ»)
export default function PageHeader({ title, children }) {
  return (
    <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
      <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
      {children && <div className="flex gap-2">{children}</div>}
    </div>
  )
}
