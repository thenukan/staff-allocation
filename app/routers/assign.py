from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine import run_assignment_engine

router = APIRouter(prefix="/assign", tags=["Assignment Engine"])


@router.post("/run", summary="Run the automatic staff assignment engine")
def run_engine(db: Session = Depends(get_db)):
    """
    Processes **all unassigned tasks** in priority order:
    `Critical → High → Medium → Low`

    For each task the engine applies 9 rules:
    1. **Qualification** — staff must hold the required certification
    2. **Working Hours** — task must fall within staff's working schedule
    3. **Leave Check** — staff on planned leave are skipped
    4. **Conflict Check** — no overlapping assignments allowed
    5. **Default Caregiver** — patient's preferred carer is tried first
    6. **Distance** — closest available qualified staff chosen next
    7. **Priority Order** — critical tasks get staff before low-priority ones
    8. **Flexible Scheduling** — finds earliest free slot within window
    9. **Fixed Enforcement** — fixed tasks must start at the exact time

    Any task that cannot be assigned creates an entry in **admin_alerts**.
    """
    return run_assignment_engine(db)
