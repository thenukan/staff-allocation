from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("/", response_model=List[schemas.TaskOut])
def list_tasks(
    priority: Optional[str] = None,
    is_assigned: Optional[bool] = None,
    task_mode: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    query = db.query(models.Task)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if is_assigned is not None:
        query = query.filter(models.Task.is_assigned == is_assigned)
    if task_mode:
        query = query.filter(models.Task.task_mode == task_mode)
    # Sort by priority order: Critical → High → Medium → Low
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    tasks = query.offset(skip).limit(limit).all()
    tasks.sort(key=lambda t: priority_order.get(t.priority.value if hasattr(t.priority, 'value') else t.priority, 99))
    return tasks


@router.get("/unassigned", response_model=List[schemas.TaskOut])
def list_unassigned_tasks(db: Session = Depends(get_db)):
    tasks = db.query(models.Task).filter(models.Task.is_assigned == False).all()
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    tasks.sort(key=lambda t: priority_order.get(t.priority.value if hasattr(t.priority, 'value') else t.priority, 99))
    return tasks


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    task = models.Task(
        **payload.model_dump(),
        created_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put("/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


@router.get("/{task_id}/assignment", response_model=schemas.TaskAssignmentOut)
def get_task_assignment(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.assignment:
        raise HTTPException(status_code=404, detail="Task has no assignment")
    return task.assignment
