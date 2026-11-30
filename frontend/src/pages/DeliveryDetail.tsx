import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Loader2, Clock } from 'lucide-react'
import { getDelivery } from '../lib/api'
import type { Delivery } from '../types'
import StatusBadge from '../components/StatusBadge'

export default function DeliveryDetail() {
  const { id } = useParams<{ id: string }>()
  const [delivery, setDelivery] = useState<Delivery | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!id) return
    setLoading(true)
    getDelivery(Number(id))
      .then(setDelivery)
      .catch(() => setError('Delivery not found.'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 size={28} className="animate-spin text-indigo-600" />
      </div>
    )
  }

  if (error || !delivery) {
    return (
      <div className="p-8">
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-red-700">
          {error || 'Delivery not found.'}
        </div>
      </div>
    )
  }

  return (
    <div className="p-8 max-w-4xl">
      {/* Back */}
      <Link
        to="/deliveries"
        className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-6"
      >
        <ArrowLeft size={15} />
        Back to Deliveries
      </Link>

      {/* Header */}
      <div className="flex items-center gap-3 mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Delivery #{delivery.id}</h1>
        <StatusBadge status={delivery.status} size="md" />
      </div>

      {/* Meta grid */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm mb-6">
        <div className="px-6 py-4 border-b border-gray-100">
          <h2 className="font-semibold text-gray-900">Delivery Details</h2>
        </div>
        <dl className="grid grid-cols-2 gap-px bg-gray-100">
          {[
            ['Event', <Link key="e" to={`/events/${delivery.event_id}`} className="text-indigo-600 hover:underline">#{delivery.event_id}</Link>],
            ['Destination', `#${delivery.destination_id}`],
            ['Attempts', delivery.attempt_count],
            ['HTTP Status', delivery.response_status_code ?? '—'],
            ['Duration', delivery.duration_ms != null ? `${delivery.duration_ms}ms` : '—'],
            ['Next retry', delivery.next_retry_at ? new Date(delivery.next_retry_at).toLocaleString() : '—'],
            ['Created', new Date(delivery.created_at).toLocaleString()],
            ['Completed', delivery.completed_at ? new Date(delivery.completed_at).toLocaleString() : '—'],
          ].map(([label, value]) => (
            <div key={String(label)} className="bg-white px-6 py-4">
              <dt className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">{label}</dt>
              <dd className="text-sm text-gray-900 font-mono">{value}</dd>
            </div>
          ))}
        </dl>
        {delivery.error_message && (
          <div className="px-6 py-4 border-t border-gray-100">
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">Error</p>
            <p className="text-sm text-red-600 font-mono">{delivery.error_message}</p>
          </div>
        )}
      </div>

      {/* Attempt history */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center gap-2">
          <Clock size={16} className="text-gray-400" />
          <h2 className="font-semibold text-gray-900">
            Attempt History ({delivery.attempts?.length ?? 0})
          </h2>
        </div>
        {!delivery.attempts || delivery.attempts.length === 0 ? (
          <div className="py-10 text-center text-gray-400 text-sm">No attempts recorded yet.</div>
        ) : (
          <div className="divide-y divide-gray-100">
            {delivery.attempts.map((att) => (
              <div key={att.id} className="px-6 py-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-medium text-gray-700">
                      Attempt #{att.attempt_number}
                    </span>
                    {att.response_status_code && (
                      <span
                        className={`text-xs font-mono px-2 py-0.5 rounded ${
                          att.response_status_code < 300
                            ? 'bg-green-50 text-green-700'
                            : 'bg-red-50 text-red-700'
                        }`}
                      >
                        {att.response_status_code}
                      </span>
                    )}
                  </div>
                  <span className="text-xs text-gray-500">
                    {new Date(att.attempted_at).toLocaleString()}
                  </span>
                </div>
                {att.duration_ms != null && (
                  <p className="text-xs text-gray-500 mb-1">{att.duration_ms}ms</p>
                )}
                {att.error_message && (
                  <p className="text-xs text-red-600 font-mono bg-red-50 px-3 py-2 rounded">
                    {att.error_message}
                  </p>
                )}
                {att.response_body && (
                  <p className="text-xs text-gray-600 font-mono bg-gray-50 px-3 py-2 rounded mt-1 truncate">
                    {att.response_body}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
