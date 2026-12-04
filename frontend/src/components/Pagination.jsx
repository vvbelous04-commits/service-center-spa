// Пагинация: «Назад», номера страниц, «Вперёд»
export default function Pagination({ page, pages, onChange }) {
  if (pages <= 1) return null

  const numbers = []
  for (let i = 1; i <= pages; i++) numbers.push(i)

  const base = 'min-w-9 rounded-lg px-3 py-1.5 text-sm ring-1 ring-slate-300 disabled:opacity-40'

  return (
    <div className="mt-4 flex flex-wrap items-center justify-center gap-1">
      <button className={base + ' bg-white hover:bg-slate-50'} disabled={page === 1}
        onClick={() => onChange(page - 1)}>
        Назад
      </button>
      {numbers.map((n) => (
        <button key={n} onClick={() => onChange(n)}
          className={base + (n === page ? ' bg-indigo-600 text-white ring-indigo-600' : ' bg-white hover:bg-slate-50')}>
          {n}
        </button>
      ))}
      <button className={base + ' bg-white hover:bg-slate-50'} disabled={page === pages}
        onClick={() => onChange(page + 1)}>
        Вперёд
      </button>
    </div>
  )
}
