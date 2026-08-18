import { useState } from "react";
import "./App.css";
import AlertsWorkspace from "./components/AlertsWorkspace";
import CopilotChat from "./components/CopilotChat";
import SimilarCases from "./components/SimilarCases";
import TransactionForm from "./components/TransactionForm";

type Tab = "score" | "copilot" | "cases" | "alerts" | "policies";

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: "score", label: "Real-Time Scoring", icon: "⚡" },
  { id: "copilot", label: "Investigation Copilot", icon: "🛡️" },
  { id: "cases", label: "Precedent Matcher", icon: "🔍" },
  { id: "alerts", label: "Alerts & Cases", icon: "📋" },
  { id: "policies", label: "SOP Knowledge Base", icon: "📚" },
];

const SOP_REGISTRY = [
  { id: "SOP-001", title: "Card-Not-Present (CNP) Fraud Investigation", category: "E-Commerce", desc: "Covers chargeback evidence, billing vs shipping mismatch, and proxy IP detection." },
  { id: "SOP-002", title: "Account Takeover (ATO) Response & Triage", category: "Account Security", desc: "Immediate credential revocation, SIM swap verification, and unauthorized outbound wire holds." },
  { id: "SOP-003", title: "Velocity Attacks & Automated Card Testing", category: "Bot Defense", desc: "Identifying BIN attacks, micro-transaction spikes, and automated checkout bots." },
  { id: "SOP-004", title: "Travel Notification & Cross-Border False Positives", category: "Travel / Geolocation", desc: "Cross-referencing airline/hotel transactions to prevent blocking legitimate traveling customers." },
  { id: "SOP-005", title: "Chargeback Dispute & Error Resolution", category: "Regulation E", desc: "10-day provisional credit mandates, 45-day investigation windows, and merchant response rules." },
  { id: "SOP-006", title: "Customer Verification & Authentication Standards", category: "Identity", desc: "Out-of-band phone verification, biometric authentication, and stepped-up KYC." },
  { id: "SOP-007", title: "Senior Fraud Investigator Escalation Matrix", category: "Escalation", desc: "Criteria for escalating cases exceeding $10,000 or organized crime syndicates." },
  { id: "SOP-008", title: "Regulatory Reporting & SAR Timelines", category: "Compliance", desc: "Suspicious Activity Report (SAR) 30-day filing mandates and federal audit trails." },
  { id: "SOP-009", title: "Model Risk Management & Human-in-the-Loop Policy", category: "AI Governance", desc: "Mandatory citation grounding, strict abstention rules, and prohibition of autonomous fraud actions." },
];

export default function App() {
  const [tab, setTab] = useState<Tab>("score");

  return (
    <div className="app-shell">
      {/* Top Banner */}
      <header className="app-header">
        <div className="header-brand">
          <div className="brand-logo">🛡️</div>
          <div>
            <h1>FinGuard AI</h1>
            <span className="app-subtitle">Credit Card Fraud Detection &amp; RAG Investigation Copilot</span>
          </div>
        </div>

        {/* Live System Badges */}
        <div className="system-status-container">
          <div className="status-pill">
            <span className="status-dot online"></span>
            <span>API: <strong>Online</strong></span>
          </div>
          <div className="status-pill">
            <span className="status-dot ai"></span>
            <span>Claude 3.5: <strong>Active</strong></span>
          </div>
          <div className="status-pill">
            <span>Threshold: <strong>0.3668</strong></span>
          </div>
        </div>
      </header>

      {/* KPI Stats Bar */}
      <div className="kpi-bar">
        <div className="kpi-item">
          <span className="kpi-label">ML Champion</span>
          <span className="kpi-value">XGBoost (PR-AUC 95%+)</span>
        </div>
        <div className="kpi-item">
          <span className="kpi-label">Explainability</span>
          <span className="kpi-value">TreeSHAP Log-Odds</span>
        </div>
        <div className="kpi-item">
          <span className="kpi-label">Retrieval Architecture</span>
          <span className="kpi-value">Dense BGE + BM25 + RRF</span>
        </div>
        <div className="kpi-item">
          <span className="kpi-label">Knowledge Base</span>
          <span className="kpi-value">9 SOPs &bull; 50 Precedents</span>
        </div>
      </div>

      {/* Modern Tabs Navigation */}
      <nav className="tab-nav">
        {TABS.map((t) => (
          <button
            key={t.id}
            className={`tab-button ${tab === t.id ? "tab-button-active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            <span className="tab-icon">{t.icon}</span>
            <span>{t.label}</span>
          </button>
        ))}
      </nav>

      {/* Main Content Area */}
      <main className="app-main">
        {tab === "score" && <TransactionForm />}
        {tab === "copilot" && <CopilotChat />}
        {tab === "cases" && <SimilarCases />}
        {tab === "alerts" && <AlertsWorkspace />}
        {tab === "policies" && (
          <div className="panel policy-registry-panel">
            <div className="panel-header-row">
              <div>
                <h2>Bank Standard Operating Procedures (SOP Knowledge Base)</h2>
                <p className="panel-subtitle">
                  The active policy repository queried by the Hybrid RAG engine. Click "Ask Copilot" to consult any procedure.
                </p>
              </div>
            </div>
            <div className="policy-cards-grid">
              {SOP_REGISTRY.map((p) => (
                <div key={p.id} className="policy-card">
                  <div className="policy-card-top">
                    <span className="policy-doc-id">{p.id}</span>
                    <span className="policy-category-pill">{p.category}</span>
                  </div>
                  <h3 className="policy-title">{p.title}</h3>
                  <p className="policy-desc">{p.desc}</p>
                  <button
                    className="btn-secondary"
                    onClick={() => {
                      setTab("copilot");
                    }}
                  >
                    💬 Ask Copilot about {p.id}
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
