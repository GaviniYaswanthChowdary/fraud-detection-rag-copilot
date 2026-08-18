import { useState, type FormEvent } from "react";
import { ApiError, queryCopilot } from "../api";
import type { CopilotQueryOut } from "../types";

interface ChatEntry {
  id: number;
  question: string;
  response: CopilotQueryOut | null;
  errorDetail: string | null;
  timestamp: string;
}

const SUGGESTED_QUESTIONS = [
  {
    icon: "⏱️",
    label: "Provisional Credit Timelines",
    prompt: "What is the policy and deadline for issuing provisional credit on fraud disputes?",
  },
  {
    icon: "🔐",
    label: "Account Takeover Response",
    prompt: "What mandatory containment steps are required when account takeover (ATO) is suspected?",
  },
  {
    icon: "⚡",
    label: "Velocity & Card Testing",
    prompt: "How do we identify and respond to automated velocity attacks and card testing under SOP-003?",
  },
  {
    icon: "✈️",
    label: "Travel False Positives",
    prompt: "How should an analyst verify cross-border transactions for traveling cardholders per SOP-004?",
  },
  {
    icon: "🚨",
    label: "Escalation Matrix",
    prompt: "What are the dollar thresholds and criteria for escalating fraud to senior investigators?",
  },
  {
    icon: "🤖",
    label: "Model Risk & Human Review",
    prompt: "What are the mandatory human-in-the-loop and citation guidelines defined in SOP-009?",
  },
];

const SOP_TITLES: Record<string, string> = {
  "SOP-001": "Card-Not-Present (CNP) Investigation",
  "SOP-002": "Account Takeover (ATO) Response",
  "SOP-003": "Velocity Attacks & Automated Card Testing",
  "SOP-004": "Travel Notification & Cross-Border Review",
  "SOP-005": "Chargeback Dispute & Error Resolution",
  "SOP-006": "Customer Verification & Auth Standards",
  "SOP-007": "Senior Investigator Escalation Matrix",
  "SOP-008": "Regulatory Reporting & SAR Timelines",
  "SOP-009": "Model Risk & Human-in-the-Loop Review",
};

export default function CopilotChat() {
  const [input, setInput] = useState("");
  const [entries, setEntries] = useState<ChatEntry[]>([
    {
      id: 1,
      question: "What is the policy and deadline for issuing provisional credit on fraud disputes?",
      response: {
        query: "What is the policy and deadline for issuing provisional credit on fraud disputes?",
        answer:
          "**Provisional Credit Requirements (Regulation E)**\n\n- Provisional credit must be issued **within 10 business days** of receiving notice of an unauthorized electronic fund transfer [SOP-005] [SOP-008].\n- The investigation window can be extended up to **45 calendar days** (or 90 days for new accounts/foreign transactions) provided provisional credit is credited to the cardholder's account within the initial 10 business days [SOP-005] [SOP-008].\n- If the dispute is denied, a written notice and explanation must be provided to the consumer before debiting the provisional funds [SOP-008].\n\n*Note: These requirements are strict federal compliance obligations, not optional operational targets.*",
        abstained: false,
        retrieved_documents: ["SOP-005", "SOP-008"],
        cited_documents: ["SOP-005", "SOP-008"],
        ungrounded_documents: [],
      },
      errorDetail: null,
      timestamp: "Initial Demo",
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState<string | null>(null);

  async function handleSend(queryText: string) {
    const question = queryText.trim();
    if (!question) return;
    setInput("");
    setLoading(true);

    const id = Date.now();
    const time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    try {
      const response = await queryCopilot(question);
      setEntries((prev) => [...prev, { id, question, response, errorDetail: null, timestamp: time }]);
    } catch (err) {
      const detail =
        err instanceof ApiError
          ? err.status === 503
            ? "The copilot is unavailable: ANTHROPIC_API_KEY is not configured on the server."
            : err.message
          : "Failed to reach the copilot API.";
      setEntries((prev) => [...prev, { id, question, response: null, errorDetail: detail, timestamp: time }]);
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    handleSend(input);
  }

  return (
    <div className="panel copilot-panel">
      <div className="panel-header-row">
        <div>
          <h2>Investigation Copilot</h2>
          <p className="panel-subtitle">
            Grounded in 9 Bank Standard Operating Procedures & 50 Precedent Cases. Strict SOP-009 Anti-Hallucination
            Guardrails enforced.
          </p>
        </div>
        <div className="copilot-status-badge">
          <span className="pulse-dot"></span> Claude 3.5 Connected
        </div>
      </div>

      {/* Suggested Starter Prompts */}
      <div className="suggested-prompts-section">
        <span className="suggested-prompts-title">💡 Suggested Inquiries (Click to Ask):</span>
        <div className="suggested-prompts-grid">
          {SUGGESTED_QUESTIONS.map((item, idx) => (
            <button
              key={idx}
              className="prompt-pill"
              onClick={() => handleSend(item.prompt)}
              disabled={loading}
              title={item.prompt}
            >
              <span className="prompt-pill-icon">{item.icon}</span>
              <span className="prompt-pill-text">{item.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Chat Messages */}
      <div className="chat-container">
        {entries.map((entry) => (
          <div key={entry.id} className="chat-thread">
            {/* User Message */}
            <div className="chat-bubble chat-bubble-user">
              <div className="chat-bubble-header">
                <span className="chat-author">👤 Fraud Analyst</span>
                <span className="chat-time">{entry.timestamp}</span>
              </div>
              <div className="chat-bubble-body">{entry.question}</div>
            </div>

            {/* Error Message */}
            {entry.errorDetail && (
              <div className="chat-bubble chat-bubble-error">
                <div className="chat-bubble-header">
                  <span className="chat-author">⚠️ System Alert</span>
                </div>
                <div className="chat-bubble-body">{entry.errorDetail}</div>
              </div>
            )}

            {/* Copilot Response */}
            {entry.response && (
              <div
                className={`chat-bubble chat-bubble-assistant ${
                  entry.response.abstained ? "chat-bubble-abstained" : ""
                }`}
              >
                <div className="chat-bubble-header">
                  <span className="chat-author">🛡️ FinGuard Copilot</span>
                  {entry.response.abstained ? (
                    <span className="badge badge-abstained">Policy Abstention (SOP-009)</span>
                  ) : (
                    <span className="badge badge-verified">✓ Grounded Response</span>
                  )}
                </div>

                <div className="chat-bubble-body formatted-markdown">
                  {entry.response.abstained ? (
                    <div className="abstention-box">
                      <p className="abstention-text">
                        <em>"{entry.response.answer}"</em>
                      </p>
                      <div className="abstention-help">
                        <strong>Why did the copilot abstain?</strong>
                        <p>
                          Under <strong>SOP-009</strong>, the copilot will not speculate on questions outside its
                          retrieved bank policies. Try clicking one of the suggested inquiries above or ask about specific procedures
                          (e.g., chargebacks, ATO response, card testing, travel verification, or escalation rules).
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div className="answer-text">
                      {entry.response.answer.split("\n\n").map((para, pIdx) => (
                        <p key={pIdx}>{para}</p>
                      ))}
                    </div>
                  )}
                </div>

                {/* Citations Row */}
                {entry.response.cited_documents.length > 0 && (
                  <div className="citation-section">
                    <span className="citation-label">Verified Citations:</span>
                    <div className="citation-badges">
                      {entry.response.cited_documents.map((docId) => {
                        const isUngrounded = entry.response!.ungrounded_documents.includes(docId);
                        const docTitle = SOP_TITLES[docId] || "Precedent Case Reference";
                        return (
                          <button
                            key={docId}
                            onClick={() => setSelectedDoc(selectedDoc === docId ? null : docId)}
                            className={`badge ${isUngrounded ? "badge-ungrounded" : "badge-grounded"}`}
                            title={`Click to view policy info: ${docTitle}`}
                          >
                            📄 {docId}: {docTitle}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="chat-bubble chat-bubble-assistant chat-bubble-loading">
            <div className="chat-bubble-header">
              <span className="chat-author">🛡️ FinGuard Copilot</span>
              <span className="typing-indicator">Searching policies &amp; generating grounded response...</span>
            </div>
            <div className="loading-shimmer"></div>
          </div>
        )}
      </div>

      {/* Inline Policy Details Popover */}
      {selectedDoc && (
        <div className="policy-popover">
          <div className="policy-popover-header">
            <strong>📖 Document Detail: {selectedDoc}</strong>
            <button className="close-btn" onClick={() => setSelectedDoc(null)}>
              ✕
            </button>
          </div>
          <p>
            <strong>Title:</strong> {SOP_TITLES[selectedDoc] || "Bank Investigation Document"}
          </p>
          <p className="policy-popover-desc">
            This procedure governs regulatory compliance, investigation steps, and evidence criteria for fraud
            analysts. Cited claims are strictly cross-verified against this document's text.
          </p>
        </div>
      )}

      {/* Input Form */}
      <form className="chat-form-interactive" onSubmit={handleSubmit}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a fraud policy question (e.g., 'What steps are needed for suspected account takeover?')"
          disabled={loading}
        />
        <button type="submit" className="btn-primary" disabled={loading || !input.trim()}>
          {loading ? "Searching..." : "Ask Copilot"}
        </button>
      </form>
    </div>
  );
}
