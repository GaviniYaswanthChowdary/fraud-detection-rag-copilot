"""Plain functions over a SQLAlchemy `Session`, not a repository class
hierarchy -- there is exactly one backing store shape (the ORM models
below), so a class layer would add indirection without adding a second
implementation to abstract over.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import FraudAlert, Investigation, Note, RagQuery, Transaction


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# --- Transactions ---


def upsert_transaction(
    db: Session,
    transaction_id: str,
    account_id: int,
    amount: float,
    merchant_category: str,
    predicted_probability: float | None = None,
    is_fraud_actual: int | None = None,
) -> Transaction:
    existing = db.get(Transaction, transaction_id)
    if existing:
        existing.predicted_probability = predicted_probability
        existing.is_fraud_actual = is_fraud_actual
        db.flush()
        return existing

    txn = Transaction(
        transaction_id=transaction_id,
        account_id=account_id,
        amount=amount,
        merchant_category=merchant_category,
        predicted_probability=predicted_probability,
        is_fraud_actual=is_fraud_actual,
    )
    db.add(txn)
    db.flush()
    return txn


def get_transaction(db: Session, transaction_id: str) -> Transaction | None:
    return db.get(Transaction, transaction_id)


# --- Fraud alerts ---


def create_alert(
    db: Session,
    transaction_id: str,
    risk_score: float,
    threshold_used: float,
    severity_tier: str,
) -> FraudAlert:
    alert = FraudAlert(
        transaction_id=transaction_id,
        risk_score=risk_score,
        threshold_used=threshold_used,
        severity_tier=severity_tier,
        status="open",
    )
    db.add(alert)
    db.flush()
    return alert


def get_alert(db: Session, alert_id: int) -> FraudAlert | None:
    return db.get(FraudAlert, alert_id)


def list_alerts(db: Session, status: str | None = None) -> list[FraudAlert]:
    stmt = select(FraudAlert)
    if status:
        stmt = stmt.where(FraudAlert.status == status)
    stmt = stmt.order_by(FraudAlert.created_at.desc())
    return list(db.scalars(stmt).all())


def update_alert_status(db: Session, alert_id: int, status: str) -> FraudAlert | None:
    alert = db.get(FraudAlert, alert_id)
    if alert is None:
        return None
    alert.status = status
    if status in ("closed", "escalated"):
        alert.closed_at = _utcnow()
    db.flush()
    return alert


# --- Investigations ---


def create_investigation(db: Session, alert_id: int, analyst: str) -> Investigation:
    investigation = Investigation(alert_id=alert_id, analyst=analyst, status="open")
    db.add(investigation)
    db.flush()
    return investigation


def get_investigation(db: Session, investigation_id: int) -> Investigation | None:
    return db.get(Investigation, investigation_id)


def close_investigation(db: Session, investigation_id: int, outcome: str) -> Investigation | None:
    investigation = db.get(Investigation, investigation_id)
    if investigation is None:
        return None
    investigation.status = "closed"
    investigation.outcome = outcome
    investigation.closed_at = _utcnow()
    db.flush()
    return investigation


# --- Notes ---


def add_note(db: Session, investigation_id: int, author: str, body: str) -> Note:
    note = Note(investigation_id=investigation_id, author=author, body=body)
    db.add(note)
    db.flush()
    return note


def list_notes(db: Session, investigation_id: int) -> list[Note]:
    stmt = select(Note).where(Note.investigation_id == investigation_id).order_by(Note.created_at)
    return list(db.scalars(stmt).all())


# --- RAG query log ---


def log_rag_query(
    db: Session,
    query: str,
    answer: str,
    abstained: bool,
    cited_documents: list[str],
    ungrounded_documents: list[str],
    investigation_id: int | None = None,
) -> RagQuery:
    record = RagQuery(
        investigation_id=investigation_id,
        query=query,
        answer=answer,
        abstained=abstained,
        cited_documents=",".join(cited_documents),
        ungrounded_documents=",".join(ungrounded_documents),
    )
    db.add(record)
    db.flush()
    return record


def list_rag_queries(db: Session, investigation_id: int) -> list[RagQuery]:
    stmt = select(RagQuery).where(RagQuery.investigation_id == investigation_id).order_by(RagQuery.created_at)
    return list(db.scalars(stmt).all())
