// Mirrors backend/app/api/schemas.py. Kept as plain interfaces (not
// generated from the OpenAPI schema) since the API surface is small and
// stable enough that a codegen step would add build complexity without
// meaningfully reducing drift risk here.

export interface TransactionIn {
  transaction_id: string;
  account_id: number;
  timestamp: string; // ISO 8601
  amount: number;
  merchant_category: string;
  card_present: boolean;
  distance_from_home_km: number;
  distance_from_last_txn_km: number;
  is_foreign_country: boolean;
  num_txn_last_1h: number;
  num_txn_last_24h: number;
  account_age_days: number;
  avg_txn_amount_30d: number;
}

export interface ShapContribution {
  feature: string;
  value: unknown;
  shap_value: number;
  direction: "increases_fraud_risk" | "decreases_fraud_risk";
}

export interface PredictionOut {
  transaction_id: string;
  predicted_probability: number;
  threshold_used: number;
  alert_created: boolean;
  alert_id: number | null;
  severity_tier: string | null;
  base_probability: number;
  top_contributors: ShapContribution[];
}

export interface SimilarCase {
  document_id: string;
  category: string;
  risk_level: string;
  outcome: string | null;
  rerank_score: number;
  snippet: string;
}

export interface SimilarCasesOut {
  query: string;
  results: SimilarCase[];
}

export interface CopilotQueryOut {
  query: string;
  answer: string;
  abstained: boolean;
  retrieved_documents: string[];
  cited_documents: string[];
  ungrounded_documents: string[];
}

export interface AlertOut {
  id: number;
  transaction_id: string;
  risk_score: number;
  threshold_used: number;
  severity_tier: string;
  status: "open" | "closed" | "escalated";
  created_at: string;
  closed_at: string | null;
}

export interface InvestigationOut {
  id: number;
  alert_id: number;
  analyst: string;
  status: "open" | "closed";
  outcome: string | null;
  opened_at: string;
  closed_at: string | null;
}

export interface NoteOut {
  id: number;
  investigation_id: number;
  author: string;
  body: string;
  created_at: string;
}

export interface ApiErrorBody {
  detail: string;
}
