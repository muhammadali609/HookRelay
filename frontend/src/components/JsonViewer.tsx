import { useState } from 'react'
import { Copy, Check } from 'lucide-react'

interface Props {
  data: unknown
  maxHeight?: string
}

export default function JsonViewer({ data, maxHeight = '400px' }: Props) {
  const [copied, setCopied] = useState(false)
  const json = JSON.stringify(data, null, 2)

  const copy = () => {
    navigator.clipboard.writeText(json).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  return (
    <div className="relative rounded-lg border border-gray-200 bg-gray-950 text-sm">
      <button
        onClick={copy}
        className="absolute top-2 right-2 flex items-center gap-1 px-2 py-1 rounded text-gray-400 hover:text-white hover:bg-gray-700 transition-colors"
        title="Copy JSON"
      >
        {copied ? <Check size={14} className="text-green-400" /> : <Copy size={14} />}
        <span className="text-xs">{copied ? 'Copied' : 'Copy'}</span>
      </button>
      <pre
        className="p-4 overflow-auto text-green-300 font-mono leading-relaxed"
        style={{ maxHeight }}
      >
        {json}
      </pre>
    </div>
  )
}
