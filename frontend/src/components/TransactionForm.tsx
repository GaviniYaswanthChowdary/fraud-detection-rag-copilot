import { useState, type FormEvent } from "react";
import { ApiError, predictTransaction } from "../api";
import type { PredictionOut } from "../types";
import RiskGauge from "./RiskGauge";
import ShapWaterfall from "./ShapWaterfall";

const MERCHANT_CATEGORIES = [
  "grocery",
  "restaurant",
  "gas_station",
  "utilities",
  "pharmacy",
  "electronics",
  "online_retail",
  "travel",
  "jewelry",
  "gift_cards",
  "crypto_exchange",
  "gambling",
];

function isoNow(): string {
  return new Date().toISOString().slice(0, 16);
}

const PRESET_SCENARIOS = [
  {
    name: "🚨 High-Risk Crypto Jump",
    badge: "High Risk",
    badgeClass: "badge-high-risk",
    data: {
      amount: 842.5,
      merchant_category: "crypto_exchange",
      card_present: false,
      distance_from_home_km: 6200,
      distance_from_last_txn_km: 5800,
      is_foreign_country: true,
      num_txn_last_1h: 1,
      num_txn_last_24h: 2,
      account_age_days: 900,
      avg_txn_amount_30d: 60,
    },
  },
  {
    name: "⚡ Card Velocity Testing",
    badge: "High Risk",
    badgeClass: "badge-high-risk",
    data: {
      amount: 14.99,
      merchant_category: "online_retail",
      card_present: false,
      distance_from_home_km: 15,
      distance_from_last_txn_km: 0,
      is_foreign_country: false,
      num_txn_last_1h: 18,
      num_txn_last_24h: 24,
      account_age_days: 120,
      avg_txn_amount_30d: 45,
    },
  },
  {
    name: "✈️ Legitimate Airport Travel",
    badge: "Low Risk",
    badgeClass: "badge-low-risk",
    data: {
      amount: 320.0,
      merchant_category: "travel",
      card_present: true,
      distance_from_home_km: 4500,
      distance_from_last_txn_km: 4200,
      is_foreign_country: true,
      num_txn_last_1h: 1,
      num_txn_last_24h: 3,
      account_age_days: 1450,
      avg_txn_amount_30d: 280,
    },
  },
  {
    name: "🛒 Routine Supermarket",
    badge: "Low Risk",
    badgeClass: "badge-low-risk",
    data: {
      amount: 54.3,
      merchant_category: "grocery",
      card_present: true,
      distance_from_home_km: 4,
      distance_from_last_txn_km: 2,
      is_foreign_country: false,
      num_txn_last_1h: 0,
      num_txn_last_24h: 1,
      account_age_days: 1800,
      avg_txn_amount_30d: 65,
    },
  },
];

const initialForm = {
  transaction_id: `txn_${Date.now()}`,
  account_id: 10234,
  timestamp: isoNow(),
  amount: 842.5,
  merchant_category: "crypto_exchange",
  card_present: false,
  distance_from_home_km: 6200,
  distance_from_last_txn_km: 5800,
  is_foreign_country: true,
  num_txn_last_1h: 1,
  num_txn_last_24h: 2,
  account_age_days: 900,
  avg_txn_amount_30d: 60,
};

export default function TransactionForm() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState<PredictionOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [activePreset, setActivePreset] = useState<number | null>(0);

  function updateField<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function applyPreset(index: number) {
    const preset = PRESET_SCENARIOS[index];
    setActivePreset(index);
    setForm((prev) => ({
      ...prev,
      transaction_id: `txn_${Date.now()}`,
      ...preset.data,
    }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const prediction = await predictTransaction({
        ...form,
        timestamp: new Date(form.timestamp).toISOString(),
      });
      setResult(prediction);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to score transaction. Is the API running?");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="panel transaction-panel">
      <div className="panel-header-row">
        <div>
          <h2>Real-Time Transaction Risk Scoring</h2>
          <p className="panel-subtitle">
            Powered by XGBoost &amp; TreeSHAP feature attribution. Scores against cost-optimized decision threshold (0.3668).
          </p>
        </div>
      </div>

      {/* 1-Click Scenario Presets */}
      <div className="preset-container">
        <span className="preset-label">⚡ 1-Click Scenario Presets:</span>
        <div className="preset-pills-row">
          {PRESET_SCENARIOS.map((preset, idx) => (
            <button
              key={idx}
              type="button"
              className={`preset-pill ${activePreset === idx ? "preset-pill-active" : ""}`}
              onClick={() => applyPreset(idx)}
            >
              <span>{preset.name}</span>
              <span className={`preset-tag ${preset.badgeClass}`}>{preset.badge}</span>
            </button>
          ))}
        </div>
      </div>

      <form className="transaction-form" onSubmit={handleSubmit}>
        <div className="form-grid">
          <label>
            <span>Transaction ID</span>
            <input value={form.transaction_id} onChange={(e) => updateField("transaction_id", e.target.value)} />
          </label>

          <label>
            <span>Account ID</span>
            <input
              type="number"
              value={form.account_id}
              onChange={(e) => updateField("account_id", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Timestamp</span>
            <input
              type="datetime-local"
              value={form.timestamp}
              onChange={(e) => updateField("timestamp", e.target.value)}
            />
          </label>

          <label>
            <span>Amount (USD)</span>
            <input
              type="number"
              step="0.01"
              value={form.amount}
              onChange={(e) => updateField("amount", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Merchant Category</span>
            <select
              value={form.merchant_category}
              onChange={(e) => updateField("merchant_category", e.target.value)}
            >
              {MERCHANT_CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c.replace(/_/g, " ")}
                </option>
              ))}
            </select>
          </label>

          <label>
            <span>Distance from Home (km)</span>
            <input
              type="number"
              step="0.1"
              value={form.distance_from_home_km}
              onChange={(e) => updateField("distance_from_home_km", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Distance from Last Txn (km)</span>
            <input
              type="number"
              step="0.1"
              value={form.distance_from_last_txn_km}
              onChange={(e) => updateField("distance_from_last_txn_km", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Txns in Last 1 Hour</span>
            <input
              type="number"
              value={form.num_txn_last_1h}
              onChange={(e) => updateField("num_txn_last_1h", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Txns in Last 24 Hours</span>
            <input
              type="number"
              value={form.num_txn_last_24h}
              onChange={(e) => updateField("num_txn_last_24h", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Account Age (Days)</span>
            <input
              type="number"
              value={form.account_age_days}
              onChange={(e) => updateField("account_age_days", Number(e.target.value))}
            />
          </label>

          <label>
            <span>Avg. Txn Amount 30d ($)</span>
            <input
              type="number"
              step="0.01"
              value={form.avg_txn_amount_30d}
              onChange={(e) => updateField("avg_txn_amount_30d", Number(e.target.value))}
            />
          </label>

          <div className="checkbox-row">
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={form.card_present}
                onChange={(e) => updateField("card_present", e.target.checked)}
              />
              <span>Card Present</span>
            </label>

            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={form.is_foreign_country}
                onChange={(e) => updateField("is_foreign_country", e.target.checked)}
              />
              <span>Foreign Country</span>
            </label>
          </div>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn-primary score-btn" disabled={loading}>
            {loading ? "Evaluating XGBoost + TreeSHAP..." : "🔍 Score Transaction"}
          </button>
        </div>
      </form>

      {error && <p className="error-text">❌ {error}</p>}

      {result && (
        <div className="results-container">
          <div className="results-header">
            <h3>Diagnostic Evaluation Results</h3>
            {result.alert_created && (
              <span className="badge badge-alert-created">🚨 Alert Escalated to SQLite (ID #{result.alert_id})</span>
            )}
          </div>
          <div className="results-grid">
            <RiskGauge
              probability={result.predicted_probability}
              threshold={result.threshold_used}
            />
            <ShapWaterfall
              baseProbability={result.base_probability}
              contributors={result.top_contributors}
            />
          </div>
        </div>
      )}
    </div>
  );
}
