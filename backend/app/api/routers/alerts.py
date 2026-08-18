"""GET/PATCH /alerts -- fraud alert list, detail, and status transitions."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.api.schemas import AlertOut, AlertStatusUpdate
from backend.app.db import repositories as repo
from backend.app.db.session import get_db

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertOut])
def list_alerts(status: Optional[str] = Query(default=None), db: Session = Depends(get_db)) -> list[AlertOut]:
    return repo.list_alerts(db, status=status)


@router.get("/{alert_id}", response_model=AlertOut)
def get_alert(alert_id: int, db: Session = Depends(get_db)) -> AlertOut:
    alert = repo.get_alert(db, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="alert not found")
    return alert


@router.patch("/{alert_id}", response_model=AlertOut)
def update_alert_status(alert_id: int, payload: AlertStatusUpdate, db: Session = Depends(get_db)) -> AlertOut:
    alert = repo.update_alert_status(db, alert_id, payload.status)
    if alert is None:
        raise HTTPException(status_code=404, detail="alert not found")
    db.commit()
    return alert
