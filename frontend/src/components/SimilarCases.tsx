import { useState, type FormEvent } from "react";
import { ApiError, fetchSimilarCases } from "../api";
import type { SimilarCase } from "../types";

const SAMPLE_CASE_SEARCHES = [
  {
    icon: "🔐",
    label: "Account Takeover & Outbound Transfer",
    query: "Account takeover with new device login, password reset and high value outbound wire",
  },
  {
    icon: "⚡",
    label: "Automated Card Velocity Burst",
    query: "Multiple rapid online micro-transactions within minutes indicating card testing bot",
  },
  {
    icon: "✈️",
    label: "Cross-Border Travel False Positive",
    query: "Customer traveling internationally with airline and hotel bookings flagged as foreign fraud",
  },
  {
    icon: "💎",
    label: "Card-Not-Present Luxury Purchases",
    query: "Card not present unauthorized order of luxury jewelry and high-end electronics",
  },
];

export default function SimilarCases() {
  const [query, setQuery] = useState("account takeover with a new device login and outbound transfer");
  const [results, setResults] = useState<SimilarCase[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSearch(searchQuery: string) {
    if (!searchQuery.trim()) return;
    setQuery(searchQuery);
    setLoading(true);
    setError(null);
    try {
      const response = await fetchSimilarCases(searchQuery, 5);
      setResults(response.results);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to fetch similar cases.");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    handleSearch(query);
  }

  return (
    <div className="panel similar-cases-panel">
      <div className="panel-header-row">
        <div>
          <h2>Similar Case Precedent Comparator</h2>
          <p className="panel-subtitle">
            Hybrid Retrieval (Dense BGE Embeddings + BM25 Lexical + Cross-Encoder Reranker) querying 50 Historical
            Investigation Precedents.
          </p>
        </div>
      </div>

      {/* Suggested Search Queries */}
      <div className="suggested-prompts-section">
        <span className="suggested-prompts-title">🔎 Quick Precedent Scenarios:</span>
        <div className="suggested-prompts-grid">
          {SAMPLE_CASE_SEARCHES.map((item, idx) => (
            <button
              key={idx}
              className="prompt-pill"
              onClick={() => handleSearch(item.query)}
              disabled={loading}
              title={item.query}
            >
              <span>{item.icon}</span>
              <span className="prompt-pill-text">{item.label}</span>
            </button>
          ))}
        </div>
      </div>

      <form className="chat-form-interactive" onSubmit={handleSubmit}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Describe the suspicious fraud pattern or transaction behavior..."
          disabled={loading}
        />
        <button type="submit" className="btn-primary" disabled={loading || !query.trim()}>
          {loading ? "Searching..." : "🔍 Find Precedents"}
        </button>
      </form>

      {error && <p className="error-text">❌ {error}</p>}

      {results && (
        <div className="results-container">
          <div className="results-header">
            <h3>Retrieved Precedent Matches ({results.length})</h3>
            <span className="badge badge-verified">RRF Fused &amp; Cross-Encoder Ranked</span>
          </div>

          <ul className="case-list">
            {results.length === 0 && <li className="empty-state">No similar cases found for this query.</li>}
            {results.map((c) => (
              <li key={c.document_id} className="case-card">
                <div className="case-card-header">
                  <span className="case-id">📄 {c.document_id}</span>
                  <div className="case-badges-group">
                    <span className={`badge badge-risk-${c.risk_level}`}>Risk: {c.risk_level.toUpperCase()}</span>
                    {c.outcome && (
                      <span className={`badge badge-outcome-${c.outcome}`}>
                        Outcome: {c.outcome.replace(/_/g, " ").toUpperCase()}
                      </span>
                    )}
                    <span className="badge badge-score">Relevance: {c.rerank_score.toFixed(2)}</span>
                  </div>
                </div>
                <div className="case-category-tag">Category: {c.category.replace(/_/g, " ").toUpperCase()}</div>
                <p className="case-snippet">{c.snippet}</p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
