import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Search, Loader2, RefreshCw } from 'lucide-react'
import { getEvents } from '../lib/api'
import type { WebhookEvent } from '../types'
import StatusBadge from '../components/StatusBadge'
import Pagination from '../components/Pagination'

const LIMIT = 20

export default function Events() {
  const [events, setEvents] = useState<WebhookEvent[]>([])
  const [total, setTotal] = useState(0)
  const [skip, setSkip] = useState(0)
  const [source, setSource] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchEvents = (s = skip, src = source, st = status) => {
    setLoading(true)
    setError('')
    getEvents({ skip: s, limit: LIMIT, source: src || undefined, status: st || undefined })
      .then((res) => {
        setEvents(res.items)
        setTotal(res.total)
      })
      .catch(() => setError('Failed to load events.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    fetchEvents(0, source, status)
    setSkip(0)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [source, status])

  const handlePageChange = (newSkip: number) => {
    setSkip(newSkip)
    fetchEvents(newSkip, source, status)
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Events</h1>
          <p className="text-gray-500 mt-1">{total} total webhook events received</p>
        </div>
        <button
          onClick={() => fetchEvents(skip, source, status)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
        >
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-5">
        <div className="relative">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Filter by source…"
            value={source}
            onChange={(e) => setSource(e.target.value)}
            className="pl-9 pr-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 w-48"
          />
        </div>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="px-3 py-2 rounded-lg border border-gray-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
        >
          <option value="">All statuses</option>
          <option value="received">Received</option>
          <option value="pending">Pending</option>
          <option value="delivered">Delivered</option>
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
        ) : events.length === 0 ? (
          <div className="py-16 text-center text-gray-400">
            <p className="text-lg font-medium mb-1">No events found</p>
            <p className="text-sm">Events will appear here when your sources send webhooks.</p>
          </div>
        ) : (
          <>
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">ID</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Source</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Type</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Status</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Received</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {events.map((ev) => (
                  <tr key={ev.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3 font-mono text-gray-500">#{ev.id}</td>
                    <td className="px-4 py-3">
                      <Link
                        to={`/events/${ev.id}`}
                        className="font-medium text-indigo-600 hover:text-indigo-700"
                      >
                        {ev.source}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-gray-700 font-mono text-xs">{ev.event_type}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={ev.status} />
                    </td>
                    <td className="px-4 py-3 text-gray-500">
                      {new Date(ev.received_at).toLocaleString()}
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
