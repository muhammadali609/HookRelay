interface Props {
  status: string
  size?: 'sm' | 'md'
}

const colorMap: Record<string, string> = {
  received:   'bg-blue-100 text-blue-800',
  pending:    'bg-yellow-100 text-yellow-800',
  processing: 'bg-purple-100 text-purple-800',
  delivered:  'bg-green-100 text-green-800',
  retrying:   'bg-orange-100 text-orange-800',
  failed:     'bg-red-100 text-red-800',
  active:     'bg-green-100 text-green-800',
  inactive:   'bg-gray-100 text-gray-600',
}

export default function StatusBadge({ status, size = 'sm' }: Props) {
  const color = colorMap[status.toLowerCase()] ?? 'bg-gray-100 text-gray-600'
  const padding = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-3 py-1 text-sm'
  return (
    <span className={`inline-flex items-center rounded-full font-medium ${padding} ${color}`}>
      {status}
    </span>
  )
}
