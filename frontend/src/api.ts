import type {
  AlertOut,
  CopilotQueryOut,
  InvestigationOut,
  NoteOut,
  PredictionOut,
  SimilarCasesOut,
  TransactionIn,
} from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(response.status, body.detail ?? response.statusText);
  }
  return response.json() as Promise<T>;
}

export function predictTransaction(payload: TransactionIn): Promise<PredictionOut> {
  return request<PredictionOut>("/predict", { method: "POST", body: JSON.stringify(payload) });
}

export function fetchSimilarCases(query: string, topK = 5): Promise<SimilarCasesOut> {
  const params = new URLSearchParams({ query, top_k: String(topK) });
  return request<SimilarCasesOut>(`/similar-cases?${params.toString()}`);
}

export function queryCopilot(query: string, investigationId?: number, topK = 5): Promise<CopilotQueryOut> {
  return request<CopilotQueryOut>("/rag/query", {
    method: "POST",
    body: JSON.stringify({ query, investigation_id: investigationId ?? null, top_k: topK }),
  });
}

export function fetchAlerts(status?: string): Promise<AlertOut[]> {
  const params = status ? `?${new URLSearchParams({ status }).toString()}` : "";
  return request<AlertOut[]>(`/alerts${params}`);
}

export function updateAlertStatus(alertId: number, status: string): Promise<AlertOut> {
  return request<AlertOut>(`/alerts/${alertId}`, { method: "PATCH", body: JSON.stringify({ status }) });
}

export function createInvestigation(alertId: number, analyst: string): Promise<InvestigationOut> {
  return request<InvestigationOut>("/investigations", {
    method: "POST",
    body: JSON.stringify({ alert_id: alertId, analyst }),
  });
}

export function closeInvestigation(investigationId: number, outcome: string): Promise<InvestigationOut> {
  return request<InvestigationOut>(`/investigations/${investigationId}/close`, {
    method: "POST",
    body: JSON.stringify({ outcome }),
  });
}

export function addNote(investigationId: number, author: string, body: string): Promise<NoteOut> {
  return request<NoteOut>(`/investigations/${investigationId}/notes`, {
    method: "POST",
    body: JSON.stringify({ author, body }),
  });
}

export function fetchNotes(investigationId: number): Promise<NoteOut[]> {
  return request<NoteOut[]>(`/investigations/${investigationId}/notes`);
}
