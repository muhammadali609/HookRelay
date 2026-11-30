import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Activity, Webhook, Server, Send, TrendingUp, AlertTriangle, Loader2 } from 'lucide-react'
import { getDashboard } from '../lib/api'
import type { DashboardStats } from '../types'

interface StatCard {
  label: string
  value: number | string
  icon: React.ComponentType<{ size?: number; className?: string }>
  color: string
  link?: string
}

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getDashboard()
      .then(setStats)
      .catch(() => setError('Failed to load dashboard stats.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 size={32} className="animate-spin text-indigo-600" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-8">
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-red-700">{error}</div>
      </div>
    )
  }

  const cards: StatCard[] = [
    {
      label: 'Total Events',
      value: stats?.total_events ?? 0,
      icon: Webhook,
      color: 'bg-blue-50 text-blue-600',
      link: '/events',
    },
    {
      label: 'Events Today',
      value: stats?.events_today ?? 0,
      icon: Activity,
      color: 'bg-indigo-50 text-indigo-600',
      link: '/events',
    },
    {
      label: 'Active Destinations',
      value: `${stats?.active_destinations ?? 0} / ${stats?.total_destinations ?? 0}`,
      icon: Server,
      color: 'bg-green-50 text-green-600',
      link: '/destinations',
    },
    {
      label: 'Success Rate',
      value: `${stats?.delivery_success_rate ?? 0}%`,
      icon: TrendingUp,
      color: 'bg-emerald-50 text-emerald-600',
      link: '/deliveries',
    },
    {
      label: 'Total Deliveries',
      value: stats?.total_deliveries ?? 0,
      icon: Send,
      color: 'bg-purple-50 text-purple-600',
      link: '/deliveries',
    },
    {
      label: 'Failed Deliveries',
      value: stats?.failed_deliveries ?? 0,
      icon: AlertTriangle,
      color: 'bg-red-50 text-red-600',
      link: '/deliveries',
    },
  ]

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">Overview of your webhook activity</p>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-8">
        {cards.map(({ label, value, icon: Icon, color, link }) => {
          const card = (
            <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex items-center justify-between mb-4">
                <div className={`w-10 h-10 rounded-lg ${color} flex items-center justify-center`}>
                  <Icon size={20} />
                </div>
              </div>
              <div className="text-3xl font-bold text-gray-900 mb-1">{value}</div>
              <div className="text-sm text-gray-500">{label}</div>
            </div>
          )
          return link ? (
            <Link key={label} to={link} className="block">
              {card}
            </Link>
          ) : (
            <div key={label}>{card}</div>
          )
        })}
      </div>

      {/* Quick links */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 shadow-sm">
        <h2 className="font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="flex flex-wrap gap-3">
          <Link
            to="/events"
            className="px-4 py-2 rounded-lg bg-indigo-50 text-indigo-700 text-sm font-medium hover:bg-indigo-100 transition-colors"
          >
            View all events
          </Link>
          <Link
            to="/destinations"
            className="px-4 py-2 rounded-lg bg-indigo-50 text-indigo-700 text-sm font-medium hover:bg-indigo-100 transition-colors"
          >
            Manage destinations
          </Link>
          <Link
            to="/deliveries"
            className="px-4 py-2 rounded-lg bg-indigo-50 text-indigo-700 text-sm font-medium hover:bg-indigo-100 transition-colors"
          >
            Check deliveries
          </Link>
        </div>
      </div>
    </div>
  )
}
