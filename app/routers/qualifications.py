from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/qualifications", tags=["Qualifications"])


@router.get("/", response_model=List[schemas.QualificationOut])
def list_qualifications(db: Session = Depends(get_db)):
    return db.query(models.Qualification).all()


@router.get("/{qual_id}", response_model=schemas.QualificationOut)
def get_qualification(qual_id: int, db: Session = Depends(get_db)):
    qual = db.query(models.Qualification).filter(models.Qualification.id == qual_id).first()
    if not qual:
        raise HTTPException(status_code=404, detail="Qualification not found")
    return qual


@router.post("/", response_model=schemas.QualificationOut, status_code=status.HTTP_201_CREATED)
def create_qualification(payload: schemas.QualificationCreate, db: Session = Depends(get_db)):
    if db.query(models.Qualification).filter(models.Qualification.name == payload.name).first():
        raise HTTPException(status_code=400, detail="Qualification already exists")
    qual = models.Qualification(**payload.model_dump())
    db.add(qual)
    db.commit()
    db.refresh(qual)
    return qual


@router.delete("/{qual_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_qualification(qual_id: int, db: Session = Depends(get_db)):
    qual = db.query(models.Qualification).filter(models.Qualification.id == qual_id).first()
    if not qual:
        raise HTTPException(status_code=404, detail="Qualification not found")
    db.delete(qual)
    db.commit()
