// Кнопка в едином стиле. variant: primary (основная), secondary, danger (удаление)
const variants = {
  primary: 'bg-indigo-600 text-white hover:bg-indigo-700',
  secondary: 'bg-white text-slate-700 ring-1 ring-slate-300 hover:bg-slate-50',
  danger: 'bg-red-600 text-white hover:bg-red-700',
}

export default function Button({ variant = 'primary', className = '', ...props }) {
  return (
    <button
      className={
        'rounded-lg px-4 py-2 text-sm font-medium transition-colors disabled:opacity-50 ' +
        variants[variant] + ' ' + className
      }
      {...props}
    />
  )
}
