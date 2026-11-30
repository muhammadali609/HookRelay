import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { RefreshCw, Loader2 } from 'lucide-react'
import { getDeliveries } from '../lib/api'
import type { Delivery } from '../types'
import StatusBadge from '../components/StatusBadge'
import Pagination from '../components/Pagination'

const LIMIT = 20

export default function Deliveries() {
  const [deliveries, setDeliveries] = useState<Delivery[]>([])
  const [total, setTotal] = useState(0)
  const [skip, setSkip] = useState(0)
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchDeliveries = (s = skip, st = status) => {
    setLoading(true)
    setError('')
    getDeliveries({ skip: s, limit: LIMIT, status: st || undefined })
      .then((res) => {
        setDeliveries(res.items)
        setTotal(res.total)
      })
      .catch(() => setError('Failed to load deliveries.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchDeliveries(0, status)
    setSkip(0)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status])

  const handlePageChange = (newSkip: number) => {
    setSkip(newSkip)
    fetchDeliveries(newSkip, status)
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Deliveries</h1>
          <p className="text-gray-500 mt-1">{total} total delivery records</p>
        </div>
        <button
          onClick={() => fetchDeliveries(skip, status)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
        >
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      {/* Filter */}
      <div className="mb-5">
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
        >
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="processing">Processing</option>
          <option value="delivered">Delivered</option>
          <option value="retrying">Retrying</option>
          <option value="failed">Failed</option>
        </select>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 size={28} className="animate-spin text-indigo-600" />
          </div>
        ) : error ? (
          <div className="p-6 text-red-600 text-sm">{error}</div>
        ) : deliveries.length === 0 ? (
          <div className="py-16 text-center text-gray-400">
            <p className="text-lg font-medium mb-1">No deliveries found</p>
            <p className="text-sm">Deliveries are created when events are routed to destinations.</p>
          </div>
        ) : (
          <>
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">ID</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Event</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Destination</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Status</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Attempts</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Response</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Created</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {deliveries.map((d) => (
                  <tr key={d.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 font-mono text-gray-500">
                      <Link
                        to={`/deliveries/${d.id}`}
                        className="text-indigo-600 hover:text-indigo-700"
                      >
                        #{d.id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 font-mono text-gray-500">
                      <Link
                        to={`/events/${d.event_id}`}
                        className="text-indigo-600 hover:text-indigo-700"
                      >
                        #{d.event_id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-gray-500 font-mono text-xs">
                      #{d.destination_id}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={d.status} />
                    </td>
                    <td className="px-4 py-3 text-gray-700 text-center">{d.attempt_count}</td>
                    <td className="px-4 py-3">
                      {d.response_status_code ? (
                        <span
                          className={`font-mono text-xs px-2 py-0.5 rounded ${
                            d.response_status_code < 300
                              ? 'bg-green-50 text-green-700'
                              : 'bg-red-50 text-red-700'
                          }`}
                        >
                          {d.response_status_code}
                        </span>
                      ) : (
                        <span className="text-gray-400">—</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-gray-500">
                      {new Date(d.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <Pagination total={total} skip={skip} limit={LIMIT} onPageChange={handlePageChange} />
          </>
        )}
      </div>
    </div>
  )
}
