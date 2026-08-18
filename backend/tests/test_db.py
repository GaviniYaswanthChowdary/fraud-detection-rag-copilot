import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.db import repositories as repo
from backend.app.db.models import Base


@pytest.fixture
def db(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


def test_upsert_transaction_creates_then_updates(db):
    txn = repo.upsert_transaction(db, "txn_1", account_id=42, amount=100.0, merchant_category="grocery")
    assert txn.transaction_id == "txn_1"
    assert txn.predicted_probability is None

    updated = repo.upsert_transaction(
        db, "txn_1", account_id=42, amount=100.0, merchant_category="grocery", predicted_probability=0.87
    )
    assert updated.predicted_probability == 0.87
    assert repo.get_transaction(db, "txn_1").predicted_probability == 0.87


def test_create_and_list_alerts(db):
    repo.upsert_transaction(db, "txn_1", account_id=1, amount=500.0, merchant_category="electronics")
    alert = repo.create_alert(db, "txn_1", risk_score=0.92, threshold_used=0.28, severity_tier="critical")

    assert alert.status == "open"
    open_alerts = repo.list_alerts(db, status="open")
    assert len(open_alerts) == 1
    assert open_alerts[0].transaction_id == "txn_1"


def test_update_alert_status_sets_closed_at(db):
    repo.upsert_transaction(db, "txn_1", account_id=1, amount=500.0, merchant_category="electronics")
    alert = repo.create_alert(db, "txn_1", risk_score=0.92, threshold_used=0.28, severity_tier="high")

    updated = repo.update_alert_status(db, alert.id, "closed")
    assert updated.status == "closed"
    assert updated.closed_at is not None


def test_update_alert_status_returns_none_for_missing_alert(db):
    assert repo.update_alert_status(db, 9999, "closed") is None


def test_investigation_and_notes_lifecycle(db):
    repo.upsert_transaction(db, "txn_1", account_id=1, amount=500.0, merchant_category="electronics")
    alert = repo.create_alert(db, "txn_1", risk_score=0.92, threshold_used=0.28, severity_tier="high")
    investigation = repo.create_investigation(db, alert.id, analyst="M. Chen")

    repo.add_note(db, investigation.id, author="M. Chen", body="Called customer, no answer.")
    repo.add_note(db, investigation.id, author="M. Chen", body="Customer confirmed unauthorized.")
    notes = repo.list_notes(db, investigation.id)
    assert [n.body for n in notes] == ["Called customer, no answer.", "Customer confirmed unauthorized."]

    closed = repo.close_investigation(db, investigation.id, outcome="confirmed_fraud")
    assert closed.status == "closed"
    assert closed.outcome == "confirmed_fraud"
    assert closed.closed_at is not None


def test_log_and_list_rag_queries(db):
    repo.upsert_transaction(db, "txn_1", account_id=1, amount=500.0, merchant_category="electronics")
    alert = repo.create_alert(db, "txn_1", risk_score=0.92, threshold_used=0.28, severity_tier="high")
    investigation = repo.create_investigation(db, alert.id, analyst="M. Chen")

    repo.log_rag_query(
        db,
        query="how long for provisional credit",
        answer="10 business days [SOP-005].",
        abstained=False,
        cited_documents=["SOP-005"],
        ungrounded_documents=[],
        investigation_id=investigation.id,
    )
    logged = repo.list_rag_queries(db, investigation.id)
    assert len(logged) == 1
    assert logged[0].cited_documents == "SOP-005"
    assert logged[0].abstained is False


def test_get_alert_returns_none_when_missing(db):
    assert repo.get_alert(db, 12345) is None
