"""POST/GET /investigations -- investigation lifecycle and case notes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.schemas import (
    InvestigationCloseIn,
    InvestigationIn,
    InvestigationOut,
    NoteIn,
    NoteOut,
)
from backend.app.db import repositories as repo
from backend.app.db.session import get_db

router = APIRouter(prefix="/investigations", tags=["investigations"])


@router.post("", response_model=InvestigationOut)
def create_investigation(payload: InvestigationIn, db: Session = Depends(get_db)) -> InvestigationOut:
    alert = repo.get_alert(db, payload.alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="alert not found")
    investigation = repo.create_investigation(db, payload.alert_id, payload.analyst)
    db.commit()
    return investigation


@router.get("/{investigation_id}", response_model=InvestigationOut)
def get_investigation(investigation_id: int, db: Session = Depends(get_db)) -> InvestigationOut:
    investigation = repo.get_investigation(db, investigation_id)
    if investigation is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    return investigation


@router.post("/{investigation_id}/close", response_model=InvestigationOut)
def close_investigation(
    investigation_id: int, payload: InvestigationCloseIn, db: Session = Depends(get_db)
) -> InvestigationOut:
    investigation = repo.close_investigation(db, investigation_id, payload.outcome)
    if investigation is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    db.commit()
    return investigation


@router.post("/{investigation_id}/notes", response_model=NoteOut)
def add_note(investigation_id: int, payload: NoteIn, db: Session = Depends(get_db)) -> NoteOut:
    investigation = repo.get_investigation(db, investigation_id)
    if investigation is None:
        raise HTTPException(status_code=404, detail="investigation not found")
    note = repo.add_note(db, investigation_id, payload.author, payload.body)
    db.commit()
    return note


@router.get("/{investigation_id}/notes", response_model=list[NoteOut])
def list_notes(investigation_id: int, db: Session = Depends(get_db)) -> list[NoteOut]:
    return repo.list_notes(db, investigation_id)
