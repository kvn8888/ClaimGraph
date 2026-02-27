import { useEffect, useRef } from 'react'

const STATUS_COLORS = {
  verified: '#22c55e',
  contradicted: '#ef4444',
  preliminary: '#eab308',
  unverified: '#6b7280',
  pending: '#374151',
}

/**
 * Canvas-based trust graph visualization.
 * Shows claims as color-coded nodes radiating from a central article node.
 * In production, replace with Neovis.js or d3-force for true Neo4j graph rendering.
 */
export default function TrustGraph({ claims, onSelectClaim }) {
  const canvasRef = useRef(null)
  const nodesRef = useRef([])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = rect.width * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)

    const w = rect.width
    const h = rect.height
    const cx = w / 2
    const cy = h / 2

    // Clear
    ctx.clearRect(0, 0, w, h)

    // Draw central article node
    ctx.beginPath()
    ctx.arc(cx, cy, 20, 0, Math.PI * 2)
    ctx.fillStyle = '#3b82f6'
    ctx.fill()
    ctx.strokeStyle = '#60a5fa'
    ctx.lineWidth = 2
    ctx.stroke()
    ctx.fillStyle = '#fff'
    ctx.font = '10px Inter, system-ui'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText('Article', cx, cy)

    // Position claims in a circle around center
    const nodes = []
    const radius = Math.min(w, h) * 0.35
    claims.forEach((claim, i) => {
      const angle = (i / Math.max(claims.length, 1)) * Math.PI * 2 - Math.PI / 2
      const x = cx + Math.cos(angle) * radius
      const y = cy + Math.sin(angle) * radius
      const color = STATUS_COLORS[claim.status] || STATUS_COLORS.pending
      const nodeRadius = 14

      // Draw edge
      ctx.beginPath()
      ctx.moveTo(cx, cy)
      ctx.lineTo(x, y)
      ctx.strokeStyle = color + '40'
      ctx.lineWidth = 1.5
      ctx.stroke()

      // Draw node
      ctx.beginPath()
      ctx.arc(x, y, nodeRadius, 0, Math.PI * 2)
      ctx.fillStyle = color
      ctx.fill()
      ctx.strokeStyle = color
      ctx.lineWidth = 1
      ctx.stroke()

      // Label
      ctx.fillStyle = '#fff'
      ctx.font = '9px Inter, system-ui'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      const label = claim.id.replace('claim-', '#')
      ctx.fillText(label, x, y)

      nodes.push({ claim, x, y, r: nodeRadius })
    })

    nodesRef.current = nodes
  }, [claims])

  const handleClick = (e) => {
    const canvas = canvasRef.current
    if (!canvas) return
    const rect = canvas.getBoundingClientRect()
    const x = e.clientX - rect.left
    const y = e.clientY - rect.top

    for (const node of nodesRef.current) {
      const dx = x - node.x
      const dy = y - node.y
      if (dx * dx + dy * dy <= node.r * node.r) {
        onSelectClaim(node.claim)
        return
      }
    }
  }

  return (
    <canvas
      ref={canvasRef}
      onClick={handleClick}
      className="w-full h-[350px] cursor-pointer"
      style={{ imageRendering: 'auto' }}
    />
  )
}
