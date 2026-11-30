interface Props {
  total: number
  skip: number
  limit: number
  onPageChange: (skip: number) => void
}

export default function Pagination({ total, skip, limit, onPageChange }: Props) {
  const page = Math.floor(skip / limit) + 1
  const totalPages = Math.ceil(total / limit)

  if (totalPages <= 1) return null

  return (
    <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200 bg-white">
      <p className="text-sm text-gray-700">
        Showing <span className="font-medium">{skip + 1}</span>–
        <span className="font-medium">{Math.min(skip + limit, total)}</span> of{' '}
        <span className="font-medium">{total}</span>
      </p>
      <div className="flex gap-1">
        <button
          onClick={() => onPageChange(Math.max(0, skip - limit))}
          disabled={page === 1}
          className="px-3 py-1 text-sm border rounded hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Prev
        </button>
        <span className="px-3 py-1 text-sm text-gray-600">
          {page} / {totalPages}
        </span>
        <button
          onClick={() => onPageChange(skip + limit)}
          disabled={page === totalPages}
          className="px-3 py-1 text-sm border rounded hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Next
        </button>
      </div>
    </div>
  )
}
