export default function TrustScore({ title, scorePercent, counts, status }) {
  const barColor = scorePercent >= 70 ? 'bg-emerald-500'
    : scorePercent >= 40 ? 'bg-yellow-500' : 'bg-red-500'

  return (
    <div className="bg-gray-900 rounded-lg border border-gray-800 p-4 mt-4">
      <div className="flex items-center justify-between mb-2">
        <h2 className="text-lg font-semibold truncate pr-4">{title}</h2>
        <span className="text-3xl font-bold tabular-nums">
          {status === 'done' ? `${scorePercent}%` : '...'}
        </span>
      </div>

      {/* Progress bar */}
      <div className="w-full bg-gray-800 rounded-full h-3 mb-3">
        <div
          className={`${barColor} h-3 rounded-full transition-all duration-700`}
          style={{ width: `${scorePercent}%` }}
        />
      </div>

      {/* Counts */}
      <div className="flex gap-6 text-sm">
        <span className="text-emerald-400">
          🟢 Verified: {counts.verified}
        </span>
        <span className="text-red-400">
          🔴 Contradicted: {counts.contradicted}
        </span>
        <span className="text-yellow-400">
          🟡 Pending: {counts.pending}
        </span>
        <span className="text-gray-400">
          Total: {counts.total}
        </span>
      </div>
    </div>
  )
}
