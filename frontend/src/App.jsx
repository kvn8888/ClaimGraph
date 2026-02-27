import { useState, useRef, useCallback } from 'react'
import ArticleInput from './components/ArticleInput'
import TrustScore from './components/TrustScore'
import ClaimFeed from './components/ClaimFeed'
import TrustGraph from './components/TrustGraph'
import ClaimDetail from './components/ClaimDetail'

export default function App() {
  const [claims, setClaims] = useState([])
  const [trustScore, setTrustScore] = useState(null)
  const [selectedClaim, setSelectedClaim] = useState(null)
  const [status, setStatus] = useState('idle') // idle, extracting, verifying, done
  const [articleTitle, setArticleTitle] = useState('')
  const eventSourceRef = useRef(null)

  const handleSubmit = useCallback(async (input) => {
    setStatus('extracting')
    setClaims([])
    setTrustScore(null)
    setSelectedClaim(null)

    const body = input.startsWith('http') ? { url: input } : { text: input }

    try {
      const resp = await fetch('/api/articles', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      const data = await resp.json()
      setArticleTitle(data.title || 'Article')

      // Set initial claims (all pending)
      setClaims(data.claims || [])
      setStatus('verifying')

      // Connect to SSE stream
      if (eventSourceRef.current) eventSourceRef.current.close()
      const es = new EventSource(`/api/articles/${data.articleId}/stream`)
      eventSourceRef.current = es

      es.addEventListener('claim-extracted', (e) => {
        const claim = JSON.parse(e.data)
        setClaims(prev => {
          if (prev.find(c => c.id === claim.id)) return prev
          return [...prev, { ...claim, status: 'pending' }]
        })
      })

      es.addEventListener('tavily-result', (e) => {
        const { claimId } = JSON.parse(e.data)
        setClaims(prev => prev.map(c =>
          c.id === claimId ? { ...c, status: 'preliminary' } : c
        ))
      })

      es.addEventListener('claim-verified', (e) => {
        const { claimId, verdict } = JSON.parse(e.data)
        setClaims(prev => prev.map(c =>
          c.id === claimId
            ? { ...c, status: verdict.status, confidence: verdict.confidence, verdict: verdict.verdict }
            : c
        ))
      })

      es.addEventListener('trust-score-updated', (e) => {
        const data = JSON.parse(e.data)
        setTrustScore(data)
      })

      es.addEventListener('done', () => {
        setStatus('done')
        es.close()
      })

      es.onerror = () => {
        setStatus('done')
        es.close()
      }
    } catch (err) {
      console.error('Submit error:', err)
      setStatus('idle')
    }
  }, [])

  const counts = {
    total: claims.length,
    verified: claims.filter(c => c.status === 'verified').length,
    contradicted: claims.filter(c => c.status === 'contradicted').length,
    pending: claims.filter(c => ['pending', 'preliminary'].includes(c.status)).length,
    unverified: claims.filter(c => c.status === 'unverified').length,
  }
  const scorePercent = counts.total > 0
    ? Math.round((counts.verified / counts.total) * 100) : 0

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      {/* Header */}
      <header className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold tracking-tight">
          <span className="text-emerald-400">Claim</span>Graph
        </h1>
        <span className="text-sm text-gray-500">AI Source Verification</span>
      </header>

      {/* Input */}
      <ArticleInput onSubmit={handleSubmit} status={status} />

      {/* Trust Score Bar */}
      {claims.length > 0 && (
        <TrustScore
          title={articleTitle}
          scorePercent={scorePercent}
          counts={counts}
          status={status}
        />
      )}

      {/* Main Content */}
      {claims.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-4 mt-4">
          {/* Graph Panel */}
          <div className="lg:col-span-3 bg-gray-900 rounded-lg border border-gray-800 p-4 min-h-[400px]">
            <h2 className="text-sm font-semibold text-gray-400 mb-3">TRUST GRAPH</h2>
            <TrustGraph claims={claims} onSelectClaim={setSelectedClaim} />
          </div>

          {/* Claim Feed */}
          <div className="lg:col-span-2 bg-gray-900 rounded-lg border border-gray-800 p-4 max-h-[500px] overflow-y-auto">
            <h2 className="text-sm font-semibold text-gray-400 mb-3">CLAIM FEED</h2>
            <ClaimFeed claims={claims} onSelect={setSelectedClaim} />
          </div>
        </div>
      )}

      {/* Claim Detail Panel */}
      {selectedClaim && (
        <ClaimDetail claim={selectedClaim} onClose={() => setSelectedClaim(null)} />
      )}
    </div>
  )
}
