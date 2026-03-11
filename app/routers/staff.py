from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/staff", tags=["Staff"])


# ── Staff CRUD ────────────────────────────────
@router.get("/", response_model=List[schemas.StaffOut])
def list_staff(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Staff).offset(skip).limit(limit).all()


@router.get("/{staff_id}", response_model=schemas.StaffOut)
def get_staff(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff


@router.post("/", response_model=schemas.StaffOut, status_code=status.HTTP_201_CREATED)
def create_staff(payload: schemas.StaffCreate, db: Session = Depends(get_db)):
    if db.query(models.Staff).filter(models.Staff.staff_id == payload.staff_id).first():
        raise HTTPException(status_code=400, detail="Staff ID already exists")
    staff = models.Staff(**payload.model_dump())
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


@router.put("/{staff_id}", response_model=schemas.StaffOut)
def update_staff(staff_id: int, payload: schemas.StaffUpdate, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(staff, field, value)
    db.commit()
    db.refresh(staff)
    return staff


@router.delete("/{staff_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_staff(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    db.delete(staff)
    db.commit()


# ── Qualifications ────────────────────────────
@router.get("/{staff_id}/qualifications", response_model=List[schemas.StaffQualificationOut])
def get_staff_qualifications(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff.qualifications


@router.post("/qualifications", response_model=schemas.StaffQualificationOut, status_code=status.HTTP_201_CREATED)
def add_qualification(payload: schemas.StaffQualificationCreate, db: Session = Depends(get_db)):
    sq = models.StaffQualification(**payload.model_dump())
    db.add(sq)
    db.commit()
    db.refresh(sq)
    return sq


@router.delete("/qualifications/{sq_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_qualification(sq_id: int, db: Session = Depends(get_db)):
    sq = db.query(models.StaffQualification).filter(models.StaffQualification.id == sq_id).first()
    if not sq:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(sq)
    db.commit()


# ── Working Hours ─────────────────────────────
@router.get("/{staff_id}/working-hours", response_model=List[schemas.WorkingHoursOut])
def get_working_hours(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff.working_hours


@router.post("/working-hours", response_model=schemas.WorkingHoursOut, status_code=status.HTTP_201_CREATED)
def add_working_hours(payload: schemas.WorkingHoursCreate, db: Session = Depends(get_db)):
    wh = models.StaffWorkingHours(**payload.model_dump())
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh


@router.delete("/working-hours/{wh_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_working_hours(wh_id: int, db: Session = Depends(get_db)):
    wh = db.query(models.StaffWorkingHours).filter(models.StaffWorkingHours.id == wh_id).first()
    if not wh:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(wh)
    db.commit()


# ── Leave ─────────────────────────────────────
@router.get("/{staff_id}/leaves", response_model=List[schemas.StaffLeaveOut])
def get_leaves(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff.leaves


@router.post("/leaves", response_model=schemas.StaffLeaveOut, status_code=status.HTTP_201_CREATED)
def add_leave(payload: schemas.StaffLeaveCreate, db: Session = Depends(get_db)):
    leave = models.StaffLeave(**payload.model_dump())
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return leave


@router.delete("/leaves/{leave_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_leave(leave_id: int, db: Session = Depends(get_db)):
    leave = db.query(models.StaffLeave).filter(models.StaffLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(leave)
    db.commit()


# ── Assignments for a staff member ────────────
@router.get("/{staff_id}/assignments", response_model=List[schemas.TaskAssignmentOut])
def get_staff_assignments(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff.assignments
