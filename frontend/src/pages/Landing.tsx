import { Link } from 'react-router-dom'
import { Zap, Shield, RefreshCw, Activity } from 'lucide-react'

const features = [
  {
    icon: Zap,
    title: 'Instant Ingestion',
    desc: 'Receive webhooks from any source instantly. No dropped events.',
  },
  {
    icon: RefreshCw,
    title: 'Automatic Retries',
    desc: 'Exponential backoff retries ensure every event reaches its destination.',
  },
  {
    icon: Shield,
    title: 'HMAC Signatures',
    desc: 'Every outgoing request is signed so your destinations can verify authenticity.',
  },
  {
    icon: Activity,
    title: 'Full Observability',
    desc: 'Track every event, delivery attempt, and failure in one place.',
  },
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-gray-100">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-indigo-600">
              <Zap size={16} className="text-white" />
            </div>
            <span className="text-lg font-semibold text-gray-900">HookRelay</span>
          </div>
          <Link
            to="/login"
            className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 transition-colors"
          >
            Sign in
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 py-24 text-center">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 text-indigo-700 text-sm font-medium mb-6">
          <Zap size={14} />
          Webhook Management Platform
        </div>
        <h1 className="text-5xl font-bold text-gray-900 leading-tight mb-6">
          Reliable webhook delivery
          <br />
          <span className="text-indigo-600">for modern backends</span>
        </h1>
        <p className="text-xl text-gray-500 mb-10 max-w-2xl mx-auto">
          HookRelay receives, routes, and reliably delivers webhook events to your destinations —
          with automatic retries, full audit trails, and HMAC signing.
        </p>
        <Link
          to="/login"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-colors shadow-lg shadow-indigo-200"
        >
          Go to Dashboard
          <Zap size={16} />
        </Link>
      </section>

      {/* Features */}
      <section className="bg-gray-50 py-24">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-gray-900 text-center mb-16">
            Everything you need
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm">
                <div className="w-10 h-10 rounded-lg bg-indigo-50 flex items-center justify-center mb-4">
                  <Icon size={20} className="text-indigo-600" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{title}</h3>
                <p className="text-sm text-gray-500 leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-100 py-8 text-center">
        <p className="text-sm text-gray-400">
          Built with FastAPI + React. Open source on{' '}
          <a
            href="https://github.com/muhammadali609/HookRelay"
            target="_blank"
            rel="noreferrer"
            className="text-indigo-600 hover:underline"
          >
            GitHub
          </a>
          .
        </p>
      </footer>
    </div>
  )
}
