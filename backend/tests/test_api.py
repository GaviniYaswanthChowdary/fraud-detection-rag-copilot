"""Integration tests for the FastAPI layer, using TestClient against the
real trained model / knowledge base / vector store already produced by
running the Phase 1-7 scripts (not mocks) -- only the DB is overridden to
an isolated per-test SQLite file so tests don't touch data/finguard.db.
"""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.api.main import app
from backend.app.db.models import Base
from backend.app.db.session import get_db

pytestmark = pytest.mark.integration


@pytest.fixture
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test_api.db'}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _transaction_payload(**overrides) -> dict:
    payload = {
        "transaction_id": "txn_test_0001",
        "account_id": 1234,
        "timestamp": datetime(2026, 6, 15, 3, 30, tzinfo=timezone.utc).isoformat(),
        "amount": 842.50,
        "merchant_category": "crypto_exchange",
        "card_present": False,
        "distance_from_home_km": 6200.0,
        "distance_from_last_txn_km": 5800.0,
        "is_foreign_country": True,
        "num_txn_last_1h": 1,
        "num_txn_last_24h": 2,
        "account_age_days": 900,
        "avg_txn_amount_30d": 60.0,
    }
    payload.update(overrides)
    return payload


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- /predict ---


def test_predict_high_risk_transaction_creates_alert(client):
    response = client.post("/predict", json=_transaction_payload())
    assert response.status_code == 200
    body = response.json()

    assert body["transaction_id"] == "txn_test_0001"
    assert 0.0 <= body["predicted_probability"] <= 1.0
    assert len(body["top_contributors"]) > 0
    # This payload mirrors a high-confidence CNP-fraud pattern from the
    # generator (far away, crypto exchange, card-not-present, low velocity
    # relative to a much higher amount) -- it should clear the threshold.
    assert body["alert_created"] is True
    assert body["alert_id"] is not None
    assert body["severity_tier"] in {"critical", "high", "medium"}


def test_predict_rejects_invalid_merchant_category(client):
    response = client.post("/predict", json=_transaction_payload(merchant_category="not_a_real_category"))
    assert response.status_code == 422


def test_predict_rejects_negative_amount(client):
    response = client.post("/predict", json=_transaction_payload(amount=-5.0))
    assert response.status_code == 422


def test_predict_persists_transaction_and_alert_retrievable(client):
    predict_response = client.post("/predict", json=_transaction_payload(transaction_id="txn_test_0002"))
    alert_id = predict_response.json()["alert_id"]
    assert alert_id is not None

    alert_response = client.get(f"/alerts/{alert_id}")
    assert alert_response.status_code == 200
    assert alert_response.json()["transaction_id"] == "txn_test_0002"


# --- /similar-cases ---


def test_similar_cases_returns_case_documents_only(client):
    response = client.get("/similar-cases", params={"query": "account takeover credential compromise", "top_k": 5})
    assert response.status_code == 200
    body = response.json()
    assert len(body["results"]) > 0
    assert all(r["document_id"].startswith("CASE-") for r in body["results"])


def test_similar_cases_rejects_empty_query(client):
    response = client.get("/similar-cases", params={"query": ""})
    assert response.status_code == 422


# --- /rag/query ---


def test_copilot_query_without_api_key_returns_503(client):
    # ANTHROPIC_API_KEY is not set in this environment/session.
    response = client.post("/rag/query", json={"query": "how long for provisional credit"})
    assert response.status_code == 503
    assert "ANTHROPIC_API_KEY" in response.json()["detail"]


# --- /alerts, /investigations, /notes ---


def test_alert_lifecycle_and_investigation_notes_flow(client):
    predict_response = client.post("/predict", json=_transaction_payload(transaction_id="txn_test_0003"))
    alert_id = predict_response.json()["alert_id"]
    assert alert_id is not None

    list_response = client.get("/alerts", params={"status": "open"})
    assert list_response.status_code == 200
    assert any(a["id"] == alert_id for a in list_response.json())

    investigation_response = client.post("/investigations", json={"alert_id": alert_id, "analyst": "M. Chen"})
    assert investigation_response.status_code == 200
    investigation_id = investigation_response.json()["id"]

    note_response = client.post(
        f"/investigations/{investigation_id}/notes",
        json={"author": "M. Chen", "body": "Called customer, confirmed unauthorized."},
    )
    assert note_response.status_code == 200

    notes_response = client.get(f"/investigations/{investigation_id}/notes")
    assert notes_response.status_code == 200
    assert len(notes_response.json()) == 1

    close_response = client.post(f"/investigations/{investigation_id}/close", json={"outcome": "confirmed_fraud"})
    assert close_response.status_code == 200
    assert close_response.json()["status"] == "closed"

    patch_response = client.patch(f"/alerts/{alert_id}", json={"status": "closed"})
    assert patch_response.status_code == 200
    assert patch_response.json()["status"] == "closed"


def test_get_alert_404_for_missing_id(client):
    response = client.get("/alerts/999999")
    assert response.status_code == 404


def test_create_investigation_404_for_missing_alert(client):
    response = client.post("/investigations", json={"alert_id": 999999, "analyst": "M. Chen"})
    assert response.status_code == 404


def test_alert_status_update_rejects_invalid_status(client):
    predict_response = client.post("/predict", json=_transaction_payload(transaction_id="txn_test_0004"))
    alert_id = predict_response.json()["alert_id"]
    response = client.patch(f"/alerts/{alert_id}", json={"status": "not_a_valid_status"})
    assert response.status_code == 422
