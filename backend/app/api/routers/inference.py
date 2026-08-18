"""POST /predict -- score a transaction, explain it, and open a fraud
alert automatically if the score crosses the Phase 2 cost-optimized
threshold."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api import deps
from backend.app.api.feature_builder import assign_severity_tier, build_feature_row
from backend.app.api.schemas import PredictionOut, ShapContribution, TransactionIn
from backend.app.db import repositories as repo
from backend.app.db.session import get_db

router = APIRouter(tags=["inference"])


@router.post("/predict", response_model=PredictionOut)
def predict(payload: TransactionIn, db: Session = Depends(get_db)) -> PredictionOut:
    model = deps.get_champion_model()
    explainer = deps.get_explainer()
    threshold = deps.get_champion_model_info()["threshold"]

    feature_row = build_feature_row(payload)
    predicted_probability = float(model.predict_proba(feature_row)[0, 1])
    explanation = explainer.explain_transaction(feature_row)

    repo.upsert_transaction(
        db,
        transaction_id=payload.transaction_id,
        account_id=payload.account_id,
        amount=payload.amount,
        merchant_category=payload.merchant_category,
        predicted_probability=predicted_probability,
    )

    alert_created = predicted_probability >= threshold
    alert_id = None
    severity_tier = None
    if alert_created:
        severity_tier = assign_severity_tier(payload.amount)
        alert = repo.create_alert(
            db,
            transaction_id=payload.transaction_id,
            risk_score=predicted_probability,
            threshold_used=threshold,
            severity_tier=severity_tier,
        )
        alert_id = alert.id

    db.commit()

    return PredictionOut(
        transaction_id=payload.transaction_id,
        predicted_probability=predicted_probability,
        threshold_used=threshold,
        alert_created=alert_created,
        alert_id=alert_id,
        severity_tier=severity_tier,
        base_probability=explanation["base_probability"],
        top_contributors=[ShapContribution(**c) for c in explanation["top_contributors"]],
    )
