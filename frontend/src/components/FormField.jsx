// Общий стиль полей ввода (используется и в других формах)
export const inputClass =
  'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 focus:outline-none'

// Поле формы: подпись и поле ввода
export default function FormField({ label, ...props }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm font-medium text-slate-700">{label}</span>
      <input className={inputClass} {...props} />
    </label>
  )
}
