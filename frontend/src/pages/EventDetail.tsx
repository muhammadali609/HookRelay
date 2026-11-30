import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, RefreshCw, Loader2, CheckCircle2, AlertCircle } from 'lucide-react'
import { getEvent, replayEvent } from '../lib/api'
import type { WebhookEvent } from '../types'
import StatusBadge from '../components/StatusBadge'
import JsonViewer from '../components/JsonViewer'

export default function EventDetail() {
  const { id } = useParams<{ id: string }>()
  const [event, setEvent] = useState<WebhookEvent | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [replaying, setReplaying] = useState(false)
  const [replayResult, setReplayResult] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    getEvent(Number(id))
      .then(setEvent)
      .catch(() => setError('Event not found.'))
      .finally(() => setLoading(false))
  }, [id])

  const handleReplay = async () => {
    if (!event) return
    setReplaying(true)
    setReplayResult(null)
    try {
      const deliveries = await replayEvent(event.id)
      const count = deliveries.length
      if (count === 0) {
        setReplayResult('No active destinations to replay to. Add or activate a destination first.')
      } else {
        setReplayResult(`Queued ${count} ${count === 1 ? 'delivery' : 'deliveries'} for replay.`)
      }
    } catch {
      setReplayResult('Replay failed — check that destinations are configured and active.')
    } finally {
      setReplaying(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 size={28} className="animate-spin text-indigo-600" />
      </div>
    )
  }

  if (error || !event) {
    return (
      <div className="p-8">
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-red-700">
          {error || 'Event not found.'}
        </div>
      </div>
    )
  }

  return (
    <div className="p-8 max-w-4xl">
      {/* Back */}
      <Link
        to="/events"
        className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-6"
      >
        <ArrowLeft size={15} />
        Back to Events
      </Link>

      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <h1 className="text-2xl font-bold text-gray-900">Event #{event.id}</h1>
            <StatusBadge status={event.status} size="md" />
          </div>
          <p className="text-gray-500 text-sm">
            Received {new Date(event.received_at).toLocaleString()}
          </p>
        </div>
        <button
          onClick={handleReplay}
          disabled={replaying}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
        >
          {replaying ? <Loader2 size={15} className="animate-spin" /> : <RefreshCw size={15} />}
          {replaying ? 'Replaying…' : 'Replay Event'}
        </button>
      </div>

      {/* Replay result banner */}
      {replayResult && (
        <div className={`flex items-start gap-2 mb-6 p-4 rounded-lg border text-sm ${
          replayResult.includes('failed')
            ? 'bg-red-50 border-red-200 text-red-700'
            : replayResult.includes('No active')
            ? 'bg-yellow-50 border-yellow-200 text-yellow-800'
            : 'bg-green-50 border-green-200 text-green-700'
        }`}>
          {replayResult.includes('failed') || replayResult.includes('No active') ? (
            <AlertCircle size={16} className="mt-0.5 flex-shrink-0" />
          ) : (
            <CheckCircle2 size={16} className="mt-0.5 flex-shrink-0" />
          )}
          {replayResult}
        </div>
      )}

      {/* Meta */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm mb-6">
        <div className="px-6 py-4 border-b border-gray-100">
          <h2 className="font-semibold text-gray-900">Event Details</h2>
        </div>
        <dl className="grid grid-cols-2 gap-px bg-gray-100">
          {[
            ['Source', event.source],
            ['Event Type', event.event_type],
            ['External ID', event.external_event_id ?? '—'],
            ['Status', <StatusBadge key="s" status={event.status} />],
          ].map(([label, value]) => (
            <div key={String(label)} className="bg-white px-6 py-4">
              <dt className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">
                {label}
              </dt>
              <dd className="text-sm text-gray-900 font-mono">{value}</dd>
            </div>
          ))}
        </dl>
      </div>

      {/* Payload */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
        <div className="px-6 py-4 border-b border-gray-100">
          <h2 className="font-semibold text-gray-900">Payload</h2>
        </div>
        <div className="p-4">
          <JsonViewer data={event.payload} maxHeight="500px" />
        </div>
      </div>
    </div>
  )
}
