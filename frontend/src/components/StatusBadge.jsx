// Цвет значка для каждого статуса заказа
const colors = {
  'принят': 'bg-sky-100 text-sky-800',
  'диагностика': 'bg-violet-100 text-violet-800',
  'в ремонте': 'bg-amber-100 text-amber-800',
  'готов': 'bg-green-100 text-green-800',
  'выдан': 'bg-slate-200 text-slate-700',
  'отменён': 'bg-red-100 text-red-800',
}

export default function StatusBadge({ status }) {
  return (
    <span className={'inline-block rounded-full px-2.5 py-0.5 text-xs font-medium whitespace-nowrap ' + colors[status]}>
      {status}
    </span>
  )
}
