'use client'

import { useState } from 'react'
import { recommendationAPI, type Recommendation } from '@/lib/api'

// Map UI budget labels → API values (low | medium | high)
function mapBudget(budget: string): string {
  if (budget.startsWith('₹₹₹₹')) return 'high'
  if (budget.startsWith('₹₹₹'))  return 'high'
  if (budget.startsWith('₹₹'))   return 'medium'
  if (budget.startsWith('₹'))    return 'low'
  return 'medium' // "Any Budget" default
}

// Map UI rating labels → API min_rating float
function mapRating(rating: string): number {
  if (rating.startsWith('4.5')) return 4.5
  if (rating.startsWith('4.0')) return 4.0
  if (rating.startsWith('3.5')) return 3.5
  return 0.0 // "Any Rating"
}

export default function Home() {
  const [location, setLocation]       = useState('')
  const [cuisine, setCuisine]         = useState('')
  const [budget, setBudget]           = useState('Any Budget')
  const [rating, setRating]           = useState('4.5+ (Best Only)')
  const [preferences, setPreferences] = useState('')

  const [loading, setLoading]                         = useState(false)
  const [error, setError]                             = useState<string | null>(null)
  const [results, setResults]                         = useState<Recommendation[] | null>(null)

  const handleFindRecommendations = async () => {
    if (!location.trim() || !cuisine.trim()) {
      setError('Please enter both a location and a cuisine.')
      return
    }

    setLoading(true)
    setError(null)
    setResults(null)

    try {
      const response = await recommendationAPI.getRecommendations({
        preferences: {
          location:                location.trim(),
          cuisine:                 cuisine.trim(),
          budget:                  mapBudget(budget),
          min_rating:              mapRating(rating),
          additional_preferences:  preferences.trim() || undefined,
        },
        top_k: 5,
      })

      if (response.success && response.recommendations.length > 0) {
        setResults(response.recommendations)
      } else {
        setError(response.message || 'No restaurants found matching your criteria.')
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Could not reach the recommendation service.'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: `
        *, *::before, *::after {
          box-sizing: border-box;
          margin: 0;
          padding: 0;
        }

        html, body {
          height: 100%;
        }

        .material-symbols-outlined {
          font-family: 'Material Symbols Outlined';
          font-weight: normal;
          font-style: normal;
          font-size: 20px;
          line-height: 1;
          letter-spacing: normal;
          text-transform: none;
          display: inline-block;
          white-space: nowrap;
          word-wrap: normal;
          direction: ltr;
          font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
          -webkit-font-smoothing: antialiased;
        }

        .page-root {
          min-height: 100vh;
          width: 100%;
          display: flex;
          flex-direction: column;
          position: relative;
          font-family: var(--font-inter), 'Inter', sans-serif;
          -webkit-font-smoothing: antialiased;
        }

        .top-red {
          height: 40vh;
          background-color: #E23744;
          display: flex;
          justify-content: center;
          align-items: flex-start;
          padding-top: 80px;
          flex-shrink: 0;
        }

        .brand-title {
          font-family: var(--font-lexend), 'Lexend', sans-serif;
          font-size: 40px;
          font-weight: 600;
          line-height: 40px;
          letter-spacing: -0.01em;
          color: #ffffff;
        }

        .bottom-white {
          flex: 1;
          background-color: #ffffff;
        }

        .card-overlay {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          display: flex;
          justify-content: center;
          padding-top: calc(40vh - 60px);
          padding-bottom: 48px;
          padding-left: 16px;
          padding-right: 16px;
        }

        .card {
          width: 100%;
          max-width: 880px;
          background-color: #ffffff;
          box-shadow: 0px 20px 50px rgba(0, 0, 0, 0.10);
          border-radius: 8px;
          border: 1px solid #e8e8e8;
          padding: 32px;
          display: flex;
          flex-direction: column;
          gap: 24px;
        }

        .card-title {
          font-family: var(--font-lexend), 'Lexend', sans-serif;
          font-size: 24px;
          font-weight: 600;
          line-height: 32px;
          color: #1b1b1b;
          text-align: center;
        }

        .inputs-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 16px;
        }

        @media (max-width: 768px) {
          .inputs-grid { grid-template-columns: repeat(2, 1fr); }
          .card { padding: 24px 16px; }
        }

        @media (max-width: 480px) {
          .inputs-grid { grid-template-columns: 1fr; }
        }

        .input-group {
          display: flex;
          flex-direction: column;
          gap: 4px;
        }

        .input-label {
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 12px;
          font-weight: 500;
          line-height: 16px;
          color: #6b7280;
          margin-left: 4px;
        }

        .input-wrapper {
          display: flex;
          align-items: center;
          padding: 8px 16px;
          background-color: #f6f3f2;
          border-radius: 8px;
          border: 1.5px solid transparent;
          transition: border-color 0.15s ease;
          gap: 8px;
        }

        .input-wrapper:focus-within {
          border-color: #E23744;
        }

        .input-icon {
          color: #E23744;
          font-size: 20px;
          flex-shrink: 0;
          user-select: none;
        }

        .input-field {
          background: transparent;
          border: none;
          outline: none;
          width: 100%;
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 14px;
          font-weight: 400;
          line-height: 20px;
          color: #1b1b1b;
          padding: 0;
        }

        .input-field::placeholder { color: #9ca3af; }

        .select-field {
          background: transparent;
          border: none;
          outline: none;
          width: 100%;
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 14px;
          font-weight: 400;
          line-height: 20px;
          color: #1b1b1b;
          padding: 0;
          cursor: pointer;
          appearance: none;
          -webkit-appearance: none;
        }

        .textarea-wrapper {
          background-color: #f6f3f2;
          border-radius: 8px;
          padding: 16px;
          border: 1.5px solid transparent;
          transition: border-color 0.15s ease;
        }

        .textarea-wrapper:focus-within { border-color: #E23744; }

        .textarea-field {
          background: transparent;
          border: none;
          outline: none;
          width: 100%;
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 14px;
          font-weight: 400;
          line-height: 20px;
          color: #1b1b1b;
          padding: 0;
          resize: none;
          height: 96px;
        }

        .textarea-field::placeholder { color: #9ca3af; }

        .cta-button {
          width: 100%;
          background-color: #E23744;
          color: #ffffff;
          padding: 16px;
          border-radius: 8px;
          border: none;
          font-family: var(--font-lexend), 'Lexend', sans-serif;
          font-size: 16px;
          font-weight: 600;
          line-height: 24px;
          cursor: pointer;
          transition: filter 0.15s ease, transform 0.1s ease;
          box-shadow: 0px 4px 12px rgba(226, 55, 68, 0.25);
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
        }

        .cta-button:hover:not(:disabled) { filter: brightness(1.08); }
        .cta-button:active:not(:disabled) { transform: scale(0.99); }
        .cta-button:disabled { opacity: 0.7; cursor: not-allowed; }

        .error-box {
          background-color: #fff0f0;
          border: 1px solid #fca5a5;
          border-radius: 8px;
          padding: 12px 16px;
          font-size: 14px;
          color: #b91c1c;
          font-family: var(--font-inter), 'Inter', sans-serif;
        }

        .results-section {
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .results-heading {
          font-family: var(--font-lexend), 'Lexend', sans-serif;
          font-size: 18px;
          font-weight: 600;
          color: #1b1b1b;
        }

        .result-card {
          background-color: #f6f3f2;
          border-radius: 8px;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 6px;
          border: 1px solid #e8e8e8;
        }

        .result-rank {
          font-family: var(--font-lexend), 'Lexend', sans-serif;
          font-size: 11px;
          font-weight: 600;
          color: #E23744;
          text-transform: uppercase;
          letter-spacing: 0.05em;
        }

        .result-name {
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 16px;
          font-weight: 600;
          color: #1b1b1b;
        }

        .result-meta {
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 13px;
          color: #5b403f;
          display: flex;
          flex-wrap: wrap;
          gap: 12px;
        }

        .result-explanation {
          font-family: var(--font-inter), 'Inter', sans-serif;
          font-size: 13px;
          color: #6b7280;
          line-height: 20px;
          border-top: 1px solid #e4bebc;
          padding-top: 8px;
          margin-top: 4px;
        }

        .spinner {
          width: 18px;
          height: 18px;
          border: 2px solid rgba(255,255,255,0.4);
          border-top-color: #ffffff;
          border-radius: 50%;
          animation: spin 0.7s linear infinite;
          flex-shrink: 0;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}} />

      <div className="page-root">
        {/* Top 40% — Red */}
        <div className="top-red">
          <span className="brand-title">zomato.rec</span>
        </div>

        {/* Bottom — White (grows to fill remaining space) */}
        <div className="bottom-white" />

        {/* Card positioned over the split */}
        <div className="card-overlay">
          <div className="card">

            {/* Title */}
            <h1 className="card-title">where would you like to go today?</h1>

            {/* 4-column inputs */}
            <div className="inputs-grid">

              <div className="input-group">
                <label className="input-label">Location</label>
                <div className="input-wrapper">
                  <span className="material-symbols-outlined input-icon">location_on</span>
                  <input className="input-field" type="text" placeholder="e.g. Indiranagar"
                    value={location} onChange={(e) => setLocation(e.target.value)} />
                </div>
              </div>

              <div className="input-group">
                <label className="input-label">Cuisine</label>
                <div className="input-wrapper">
                  <span className="material-symbols-outlined input-icon">restaurant</span>
                  <input className="input-field" type="text" placeholder="Italian, South Indian..."
                    value={cuisine} onChange={(e) => setCuisine(e.target.value)} />
                </div>
              </div>

              <div className="input-group">
                <label className="input-label">Budget</label>
                <div className="input-wrapper">
                  <span className="material-symbols-outlined input-icon">payments</span>
                  <select className="select-field" value={budget} onChange={(e) => setBudget(e.target.value)}>
                    <option>Any Budget</option>
                    <option>₹ (Pocket Friendly)</option>
                    <option>₹₹ (Mid-range)</option>
                    <option>₹₹₹ (Premium)</option>
                    <option>₹₹₹₹ (Luxury)</option>
                  </select>
                </div>
              </div>

              <div className="input-group">
                <label className="input-label">Rating</label>
                <div className="input-wrapper">
                  <span className="material-symbols-outlined input-icon">star</span>
                  <select className="select-field" value={rating} onChange={(e) => setRating(e.target.value)}>
                    <option>4.5+ (Best Only)</option>
                    <option>4.0+ (Great)</option>
                    <option>3.5+ (Good)</option>
                    <option>Any Rating</option>
                  </select>
                </div>
              </div>

            </div>

            {/* Additional preferences */}
            <div className="input-group">
              <label className="input-label">Additional preferences</label>
              <div className="textarea-wrapper">
                <textarea className="textarea-field"
                  placeholder="e.g. Rooftop seating, pet-friendly, quiet for dates, or specific dietary requirements like vegan options..."
                  value={preferences} onChange={(e) => setPreferences(e.target.value)} />
              </div>
            </div>

            {/* Error */}
            {error && <div className="error-box">{error}</div>}

            {/* CTA */}
            <button className="cta-button" onClick={handleFindRecommendations} disabled={loading}>
              {loading ? (
                <>
                  <span className="spinner" />
                  Finding recommendations…
                </>
              ) : (
                'Find Recommendations'
              )}
            </button>

            {/* Results */}
            {results && results.length > 0 && (
              <div className="results-section">
                <p className="results-heading">Top {results.length} picks for you</p>
                {results.map((rec) => (
                  <div key={rec.rank} className="result-card">
                    <span className="result-rank">#{rec.rank}</span>
                    <span className="result-name">{rec.restaurant.name}</span>
                    <div className="result-meta">
                      <span>📍 {rec.restaurant.location}</span>
                      <span>🍴 {rec.restaurant.cuisine}</span>
                      <span>⭐ {rec.restaurant.rating}/5.0</span>
                      {rec.restaurant.estimated_cost && (
                        <span>💰 ₹{rec.restaurant.estimated_cost} for two</span>
                      )}
                    </div>
                    <p className="result-explanation">{rec.explanation}</p>
                  </div>
                ))}
              </div>
            )}

          </div>
        </div>
      </div>
    </>
  )
}
