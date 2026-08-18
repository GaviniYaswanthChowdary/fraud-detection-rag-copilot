import { useEffect, useState, type FormEvent } from "react";
import {
  addNote,
  ApiError,
  closeInvestigation,
  createInvestigation,
  fetchAlerts,
  fetchNotes,
  updateAlertStatus,
} from "../api";
import type { AlertOut, InvestigationOut, NoteOut } from "../types";

export default function AlertsWorkspace() {
  const [statusFilter, setStatusFilter] = useState<string>("open");
  const [alerts, setAlerts] = useState<AlertOut[]>([]);
  const [selectedAlert, setSelectedAlert] = useState<AlertOut | null>(null);
  const [investigation, setInvestigation] = useState<InvestigationOut | null>(null);
  const [notes, setNotes] = useState<NoteOut[]>([]);
  const [analystName, setAnalystName] = useState("");
  const [noteAuthor, setNoteAuthor] = useState("");
  const [noteBody, setNoteBody] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function loadAlerts() {
    try {
      setAlerts(await fetchAlerts(statusFilter === "all" ? undefined : statusFilter));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load alerts.");
    }
  }

  useEffect(() => {
    loadAlerts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  function selectAlert(alert: AlertOut) {
    setSelectedAlert(alert);
    setInvestigation(null);
    setNotes([]);
    setError(null);
  }

  async function handleOpenInvestigation(e: FormEvent) {
    e.preventDefault();
    if (!selectedAlert || !analystName.trim()) return;
    try {
      const inv = await createInvestigation(selectedAlert.id, analystName.trim());
      setInvestigation(inv);
      setNoteAuthor(analystName.trim());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to open investigation.");
    }
  }

  async function handleAddNote(e: FormEvent) {
    e.preventDefault();
    if (!investigation || !noteBody.trim()) return;
    try {
      await addNote(investigation.id, noteAuthor || "analyst", noteBody.trim());
      setNoteBody("");
      setNotes(await fetchNotes(investigation.id));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to add note.");
    }
  }

  async function handleCloseInvestigation(outcome: string) {
    if (!investigation) return;
    try {
      const closed = await closeInvestigation(investigation.id, outcome);
      setInvestigation(closed);
      if (selectedAlert) {
        const updatedAlert = await updateAlertStatus(selectedAlert.id, "closed");
        setSelectedAlert(updatedAlert);
        loadAlerts();
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to close investigation.");
    }
  }

  return (
    <div className="panel alerts-workspace">
      <h2>Alerts &amp; Investigations</h2>

      <div className="alerts-columns">
        <div className="alerts-list-column">
          <div className="filter-row">
            <label>
              Status
              <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
                <option value="open">Open</option>
                <option value="closed">Closed</option>
                <option value="escalated">Escalated</option>
                <option value="all">All</option>
              </select>
            </label>
          </div>
          <ul className="alert-list">
            {alerts.length === 0 && <li className="empty-state">No alerts.</li>}
            {alerts.map((alert) => (
              <li
                key={alert.id}
                className={`alert-list-item ${selectedAlert?.id === alert.id ? "alert-list-item-active" : ""}`}
                onClick={() => selectAlert(alert)}
              >
                <span className={`badge badge-severity-${alert.severity_tier}`}>{alert.severity_tier}</span>
                <span className="alert-txn-id">{alert.transaction_id}</span>
                <span className="alert-score">{(alert.risk_score * 100).toFixed(0)}%</span>
                <span className={`badge badge-status-${alert.status}`}>{alert.status}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="alert-detail-column">
          {error && <p className="error-text">{error}</p>}
          {!selectedAlert && <p className="empty-state">Select an alert to investigate.</p>}

          {selectedAlert && (
            <div className="alert-detail">
              <h3>Alert #{selectedAlert.id}</h3>
              <dl className="alert-meta">
                <dt>Transaction</dt>
                <dd>{selectedAlert.transaction_id}</dd>
                <dt>Risk score</dt>
                <dd>{(selectedAlert.risk_score * 100).toFixed(1)}%</dd>
                <dt>Severity</dt>
                <dd>{selectedAlert.severity_tier}</dd>
                <dt>Status</dt>
                <dd>{selectedAlert.status}</dd>
              </dl>

              {!investigation ? (
                <form className="inline-form" onSubmit={handleOpenInvestigation}>
                  <input
                    placeholder="Your name"
                    value={analystName}
                    onChange={(e) => setAnalystName(e.target.value)}
                  />
                  <button type="submit">Open investigation</button>
                </form>
              ) : (
                <div className="investigation-panel">
                  <p>
                    Investigation #{investigation.id} -- analyst: {investigation.analyst} -- status:{" "}
                    {investigation.status}
                    {investigation.outcome ? ` (${investigation.outcome.replace(/_/g, " ")})` : ""}
                  </p>

                  <ul className="note-list">
                    {notes.map((note) => (
                      <li key={note.id} className="note-item">
                        <strong>{note.author}</strong>: {note.body}
                      </li>
                    ))}
                  </ul>

                  {investigation.status === "open" && (
                    <>
                      <form className="inline-form" onSubmit={handleAddNote}>
                        <input
                          placeholder="Add a case note..."
                          value={noteBody}
                          onChange={(e) => setNoteBody(e.target.value)}
                        />
                        <button type="submit">Add note</button>
                      </form>
                      <div className="close-actions">
                        <span>Close as:</span>
                        {["confirmed_fraud", "false_positive", "fraud_prevented", "under_investigation"].map(
                          (outcome) => (
                            <button
                              key={outcome}
                              type="button"
                              className="outcome-button"
                              onClick={() => handleCloseInvestigation(outcome)}
                            >
                              {outcome.replace(/_/g, " ")}
                            </button>
                          ),
                        )}
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
