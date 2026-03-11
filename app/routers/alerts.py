from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/alerts", tags=["Admin Alerts"])


@router.get("/", response_model=List[schemas.AdminAlertOut])
def list_alerts(resolved: bool = None, db: Session = Depends(get_db)):
    query = db.query(models.AdminAlert)
    if resolved is not None:
        query = query.filter(models.AdminAlert.resolved == resolved)
    return query.all()


@router.get("/{alert_id}", response_model=schemas.AdminAlertOut)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(models.AdminAlert).filter(models.AdminAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.post("/", response_model=schemas.AdminAlertOut, status_code=status.HTTP_201_CREATED)
def create_alert(payload: schemas.AdminAlertCreate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == payload.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    existing = db.query(models.AdminAlert).filter(models.AdminAlert.task_id == payload.task_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Alert already exists for this task")

    alert = models.AdminAlert(
        **payload.model_dump(),
        created_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.patch("/{alert_id}/resolve", response_model=schemas.AdminAlertOut)
def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(models.AdminAlert).filter(models.AdminAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.resolved = True
    db.commit()
    db.refresh(alert)
    return alert


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(models.AdminAlert).filter(models.AdminAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    db.delete(alert)
    db.commit()
