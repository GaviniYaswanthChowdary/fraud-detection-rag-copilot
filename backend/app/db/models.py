"""SQLAlchemy 2.0 ORM models for transaction/alert/investigation persistence.

Five tables, matching the entities the FastAPI layer (Phase 8) and the
future React workspace (Phase 10) actually need to persist across
requests: a scored transaction, the alert it may have triggered, the
investigation opened against that alert, the analyst's notes on it, and a
log of every RAG copilot query asked during that investigation (useful
both for the analyst's own record and for Phase 11's evaluation harness).
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id: Mapped[str] = mapped_column(String, primary_key=True)
    account_id: Mapped[int] = mapped_column(Integer)
    amount: Mapped[float] = mapped_column(Float)
    merchant_category: Mapped[str] = mapped_column(String)
    predicted_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_fraud_actual: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    alerts: Mapped[list["FraudAlert"]] = relationship(back_populates="transaction")


class FraudAlert(Base):
    __tablename__ = "fraud_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[str] = mapped_column(ForeignKey("transactions.transaction_id"))
    risk_score: Mapped[float] = mapped_column(Float)
    threshold_used: Mapped[float] = mapped_column(Float)
    severity_tier: Mapped[str] = mapped_column(String)  # SOP-007 tiers: critical/high/medium/low
    status: Mapped[str] = mapped_column(String, default="open")  # open | closed | escalated
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    transaction: Mapped["Transaction"] = relationship(back_populates="alerts")
    investigations: Mapped[list["Investigation"]] = relationship(back_populates="alert")


class Investigation(Base):
    __tablename__ = "investigations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    alert_id: Mapped[int] = mapped_column(ForeignKey("fraud_alerts.id"))
    analyst: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="open")  # open | closed
    outcome: Mapped[str | None] = mapped_column(String, nullable=True)  # mirrors KB outcome vocabulary
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    alert: Mapped["FraudAlert"] = relationship(back_populates="investigations")
    notes: Mapped[list["Note"]] = relationship(back_populates="investigation")
    rag_queries: Mapped[list["RagQuery"]] = relationship(back_populates="investigation")


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    investigation_id: Mapped[int] = mapped_column(ForeignKey("investigations.id"))
    author: Mapped[str] = mapped_column(String)
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    investigation: Mapped["Investigation"] = relationship(back_populates="notes")


class RagQuery(Base):
    __tablename__ = "rag_queries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    investigation_id: Mapped[int | None] = mapped_column(ForeignKey("investigations.id"), nullable=True)
    query: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    abstained: Mapped[bool] = mapped_column(default=False)
    cited_documents: Mapped[str] = mapped_column(String, default="")  # comma-joined document IDs
    ungrounded_documents: Mapped[str] = mapped_column(String, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    investigation: Mapped["Investigation"] = relationship(back_populates="rag_queries")
