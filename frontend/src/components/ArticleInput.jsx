import { useState } from 'react'

export default function ArticleInput({ onSubmit, status }) {
  const [input, setInput] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!input.trim() || status === 'extracting' || status === 'verifying') return
    onSubmit(input.trim())
  }

  const isLoading = status === 'extracting' || status === 'verifying'

  return (
    <form onSubmit={handleSubmit} className="mb-6">
      <div className="flex gap-3">
        <input
          type="text"
          className="flex-1 bg-gray-900 border border-gray-700 rounded-lg px-4 py-3
                     text-gray-100 placeholder-gray-500 focus:outline-none focus:border-emerald-500
                     transition-colors"
          placeholder="Paste article URL or text to verify..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="bg-emerald-600 hover:bg-emerald-500 disabled:bg-gray-700
                     disabled:text-gray-500 text-white font-semibold px-6 py-3
                     rounded-lg transition-colors whitespace-nowrap"
        >
          {isLoading ? (
            <span className="flex items-center gap-2">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10"
                  stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              {status === 'extracting' ? 'Extracting...' : 'Verifying...'}
            </span>
          ) : 'Verify Article'}
        </button>
      </div>
    </form>
  )
}
