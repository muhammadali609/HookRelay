import { useEffect, useState } from 'react'
import { Loader2, User as UserIcon, Key, Globe } from 'lucide-react'
import { getMe } from '../lib/api'
import type { User } from '../types'

export default function Settings() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getMe()
      .then(setUser)
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 size={28} className="animate-spin text-indigo-600" />
      </div>
    )
  }

  return (
    <div className="p-8 max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900 mb-1">Settings</h1>
      <p className="text-gray-500 mb-8">Account and API configuration</p>

      {/* Account info */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm mb-6">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center gap-2">
          <UserIcon size={16} className="text-gray-400" />
          <h2 className="font-semibold text-gray-900">Account</h2>
        </div>
        <div className="p-6 space-y-4">
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Username</label>
            <p className="mt-1 text-sm font-mono text-gray-900">{user?.username}</p>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Email</label>
            <p className="mt-1 text-sm font-mono text-gray-900">{user?.email}</p>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Role</label>
            <p className="mt-1 text-sm text-gray-900">{user?.is_admin ? 'Administrator' : 'User'}</p>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Account created</label>
            <p className="mt-1 text-sm text-gray-900">
              {user?.created_at ? new Date(user.created_at).toLocaleString() : '—'}
            </p>
          </div>
        </div>
      </div>

      {/* API info */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm mb-6">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center gap-2">
          <Key size={16} className="text-gray-400" />
          <h2 className="font-semibold text-gray-900">API</h2>
        </div>
        <div className="p-6 space-y-4">
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Base URL</label>
            <p className="mt-1 text-sm font-mono text-gray-900 bg-gray-50 px-3 py-2 rounded">
              {window.location.origin}/api
            </p>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Auth scheme</label>
            <p className="mt-1 text-sm text-gray-900">Bearer token (JWT)</p>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 uppercase tracking-wide">Interactive docs</label>
            <a
              href="/api/docs"
              target="_blank"
              rel="noreferrer"
              className="mt-1 block text-sm text-indigo-600 hover:text-indigo-700 hover:underline"
            >
              /api/docs — Swagger UI ↗
            </a>
          </div>
        </div>
      </div>

      {/* Webhook ingestion */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
        <div className="px-6 py-4 border-b border-gray-100 flex items-center gap-2">
          <Globe size={16} className="text-gray-400" />
          <h2 className="font-semibold text-gray-900">Webhook Ingestion</h2>
        </div>
        <div className="p-6">
          <p className="text-sm text-gray-600 mb-4">
            Send webhook events to this endpoint from any external service:
          </p>
          <div className="bg-gray-950 rounded-lg p-4 font-mono text-sm text-green-300">
            <p className="text-gray-500 mb-1"># POST your webhook here</p>
            <p>{window.location.origin}/api/webhooks/<span className="text-yellow-300">{'{'}</span>source<span className="text-yellow-300">{'}'}</span></p>
            <p className="text-gray-500 mt-2 text-xs"># source = any identifier, e.g. stripe, github, custom</p>
          </div>
          <p className="mt-3 text-xs text-gray-500">
            Include <code className="bg-gray-100 px-1 rounded">type</code> and <code className="bg-gray-100 px-1 rounded">id</code> fields in the payload body for best tracking.
          </p>
        </div>
      </div>
    </div>
  )
}
