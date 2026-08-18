"""Pydantic v2 request/response schemas for the FastAPI layer."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.app.ml.data_generator import MERCHANT_CATEGORIES


class TransactionIn(BaseModel):
    """Raw, observable transaction fields -- everything derived (merchant
    risk flag, hour/day/weekend, ratio-to-average) is computed server-side
    in `feature_builder.py` rather than trusted from the client, so the
    model always sees internally-consistent features."""

    transaction_id: str
    account_id: int
    timestamp: datetime
    amount: float = Field(gt=0)
    merchant_category: str
    card_present: bool
    distance_from_home_km: float = Field(ge=0)
    distance_from_last_txn_km: float = Field(ge=0)
    is_foreign_country: bool
    num_txn_last_1h: int = Field(ge=0)
    num_txn_last_24h: int = Field(ge=0)
    account_age_days: int = Field(ge=0)
    avg_txn_amount_30d: float = Field(gt=0)

    @field_validator("merchant_category")
    @classmethod
    def _validate_merchant_category(cls, v: str) -> str:
        if v not in MERCHANT_CATEGORIES:
            raise ValueError(f"merchant_category must be one of {MERCHANT_CATEGORIES}")
        return v


class ShapContribution(BaseModel):
    feature: str
    value: Any
    shap_value: float
    direction: str


class PredictionOut(BaseModel):
    transaction_id: str
    predicted_probability: float
    threshold_used: float
    alert_created: bool
    alert_id: Optional[int] = None
    severity_tier: Optional[str] = None
    base_probability: float
    top_contributors: list[ShapContribution]


class SimilarCase(BaseModel):
    document_id: str
    category: str
    risk_level: str
    outcome: Optional[str] = None
    rerank_score: float
    snippet: str


class SimilarCasesOut(BaseModel):
    query: str
    results: list[SimilarCase]


class CopilotQueryIn(BaseModel):
    query: str = Field(min_length=1)
    investigation_id: Optional[int] = None
    top_k: int = Field(default=5, ge=1, le=20)


class CopilotQueryOut(BaseModel):
    query: str
    answer: str
    abstained: bool
    retrieved_documents: list[str]
    cited_documents: list[str]
    ungrounded_documents: list[str]


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    transaction_id: str
    risk_score: float
    threshold_used: float
    severity_tier: str
    status: str
    created_at: datetime
    closed_at: Optional[datetime] = None


class AlertStatusUpdate(BaseModel):
    status: str = Field(pattern="^(open|closed|escalated)$")


class InvestigationIn(BaseModel):
    alert_id: int
    analyst: str


class InvestigationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alert_id: int
    analyst: str
    status: str
    outcome: Optional[str] = None
    opened_at: datetime
    closed_at: Optional[datetime] = None


class InvestigationCloseIn(BaseModel):
    outcome: str


class NoteIn(BaseModel):
    author: str
    body: str = Field(min_length=1)


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    investigation_id: int
    author: str
    body: str
    created_at: datetime
