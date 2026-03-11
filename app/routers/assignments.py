from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/assignments", tags=["Task Assignments"])


@router.get("/", response_model=List[schemas.TaskAssignmentOut])
def list_assignments(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.TaskAssignment).offset(skip).limit(limit).all()


@router.get("/{assignment_id}", response_model=schemas.TaskAssignmentOut)
def get_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.query(models.TaskAssignment).filter(models.TaskAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment


@router.post("/", response_model=schemas.TaskAssignmentOut, status_code=status.HTTP_201_CREATED)
def create_assignment(payload: schemas.TaskAssignmentCreate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == payload.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.is_assigned:
        raise HTTPException(status_code=400, detail="Task is already assigned")

    staff = db.query(models.Staff).filter(models.Staff.id == payload.staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")

    assignment = models.TaskAssignment(
        **payload.model_dump(),
        assigned_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    )
    db.add(assignment)

    task.is_assigned = True
    db.commit()
    db.refresh(assignment)
    return assignment


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = db.query(models.TaskAssignment).filter(models.TaskAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    # Un-flag the task
    task = db.query(models.Task).filter(models.Task.id == assignment.task_id).first()
    if task:
        task.is_assigned = False

    db.delete(assignment)
    db.commit()
