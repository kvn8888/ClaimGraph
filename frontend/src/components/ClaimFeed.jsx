const STATUS_STYLES = {
  verified: { icon: '🟢', label: 'VERIFIED', bg: 'border-emerald-700 bg-emerald-950' },
  contradicted: { icon: '🔴', label: 'CONTRADICTED', bg: 'border-red-700 bg-red-950' },
  unverified: { icon: '⚪', label: 'UNVERIFIED', bg: 'border-gray-700 bg-gray-900' },
  preliminary: { icon: '🟡', label: 'SEARCHING', bg: 'border-yellow-700 bg-yellow-950' },
  pending: { icon: '⏳', label: 'PENDING', bg: 'border-gray-700 bg-gray-900' },
}

export default function ClaimFeed({ claims, onSelect }) {
  // Sort: contradicted first, then preliminary, then verified, then pending
  const sorted = [...claims].sort((a, b) => {
    const order = { contradicted: 0, preliminary: 1, verified: 2, unverified: 3, pending: 4 }
    return (order[a.status] ?? 5) - (order[b.status] ?? 5)
  })

  return (
    <div className="space-y-2">
      {sorted.map((claim) => {
        const s = STATUS_STYLES[claim.status] || STATUS_STYLES.pending
        return (
          <button
            key={claim.id}
            onClick={() => onSelect(claim)}
            className={`w-full text-left p-3 rounded-lg border ${s.bg}
                        hover:brightness-125 transition-all cursor-pointer`}
          >
            <div className="flex items-start gap-2">
              <span className="text-lg shrink-0">{s.icon}</span>
              <div className="min-w-0">
                <div className="text-xs font-semibold text-gray-400 mb-1">
                  {s.label}
                  {claim.fromImage && <span className="ml-2 text-purple-400">📊 FROM CHART</span>}
                  {claim.confidence > 0 && (
                    <span className="ml-2 text-gray-500">
                      ({Math.round(claim.confidence * 100)}%)
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-200 line-clamp-2">{claim.text}</p>
                {claim.verdict && (
                  <p className="text-xs text-gray-400 mt-1 line-clamp-1">{claim.verdict}</p>
                )}
              </div>
            </div>
          </button>
        )
      })}

      {claims.length === 0 && (
        <p className="text-sm text-gray-500 text-center py-8">
          Claims will appear here as they're extracted...
        </p>
      )}
    </div>
  )
}
