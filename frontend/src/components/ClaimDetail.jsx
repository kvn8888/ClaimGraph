export default function ClaimDetail({ claim, onClose }) {
  if (!claim) return null

  const statusIcons = {
    verified: '🟢',
    contradicted: '🔴',
    unverified: '⚪',
    preliminary: '🟡',
    pending: '⏳',
  }

  return (
    <div className="mt-4 bg-gray-900 rounded-lg border border-gray-800 p-5">
      <div className="flex justify-between items-start mb-3">
        <h2 className="text-sm font-semibold text-gray-400">CLAIM DETAIL</h2>
        <button
          onClick={onClose}
          className="text-gray-500 hover:text-gray-300 text-lg leading-none"
        >
          ×
        </button>
      </div>

      <div className="space-y-3">
        {/* Claim text */}
        <div>
          <p className="text-base text-gray-100 font-medium">"{claim.text}"</p>
        </div>

        {/* Status */}
        <div className="flex items-center gap-3 text-sm">
          <span className="text-lg">{statusIcons[claim.status] || '⏳'}</span>
          <span className="font-semibold uppercase text-gray-300">{claim.status}</span>
          {claim.confidence > 0 && (
            <span className="text-gray-500">
              (confidence: {Math.round(claim.confidence * 100)}%)
            </span>
          )}
        </div>

        {/* Verdict */}
        {claim.verdict && (
          <div>
            <p className="text-sm text-gray-400 font-semibold mb-1">VERDICT</p>
            <p className="text-sm text-gray-300">{claim.verdict}</p>
          </div>
        )}

        {/* Metadata */}
        <div className="flex gap-4 text-xs text-gray-500">
          <span>Type: {claim.claimType || 'general'}</span>
          <span>Extracted by: {claim.extractedBy || 'unknown'}</span>
          {claim.fromImage && <span className="text-purple-400">📊 From chart (Reka Vision)</span>}
        </div>

        {/* Placeholder for evidence (loaded from /api/claims/:id) */}
        <div className="mt-3 pt-3 border-t border-gray-800">
          <p className="text-xs text-gray-500">
            Click "View Evidence" to see full source chain (loads from Neo4j).
          </p>
          <button className="mt-2 text-xs text-emerald-400 hover:text-emerald-300">
            View Evidence →
          </button>
        </div>
      </div>
    </div>
  )
}
