"""
engine.py — Automatic Staff Assignment Engine

Applies all 9 assignment rules:
  Rule 1  — Qualification filter
  Rule 2  — Working hours check
  Rule 3  — Leave schedule check
  Rule 4  — Schedule conflict detection
  Rule 5  — Default caregiver preference
  Rule 6  — Distance-based optimization (closest staff first)
  Rule 7  — Priority-ordered processing (Critical → High → Medium → Low)
  Rule 8  — Flexible task slot finding
  Rule 9  — Fixed task strict enforcement
"""

from datetime import datetime, time as dtime, timedelta
from math import radians, cos, sin, asin, sqrt
from sqlalchemy.orm import Session

from app import models

# ── Constants ─────────────────────────────────
PRIORITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


# ══════════════════════════════════════════════
# Utility helpers
# ══════════════════════════════════════════════

def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Straight-line distance between two GPS points in kilometres."""
    R = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * R * asin(sqrt(a))


def _parse_dt(s: str) -> datetime:
    """Parse 'YYYY-MM-DD HH:MM' string to datetime."""
    return datetime.strptime(s, "%Y-%m-%d %H:%M")


def _parse_time(s: str) -> dtime:
    """Parse 'HH:MM' string to time."""
    h, m = s.split(":")
    return dtime(int(h), int(m))


# ══════════════════════════════════════════════
# Rule helpers
# ══════════════════════════════════════════════

def _is_on_leave(staff: models.Staff, task_date_str: str) -> bool:
    """Rule 3 — True if the staff member is on planned leave on task_date."""
    task_date = datetime.strptime(task_date_str, "%Y-%m-%d").date()
    for leave in staff.leaves:
        leave_start = datetime.strptime(leave.leave_start, "%Y-%m-%d").date()
        leave_end   = datetime.strptime(leave.leave_end,   "%Y-%m-%d").date()
        if leave_start <= task_date <= leave_end:
            return True
    return False


def _within_working_hours(
    staff: models.Staff,
    task_date_str: str,
    start_hhmm: str,
    end_hhmm: str,
) -> bool:
    """Rule 2 — True if the time window falls inside the staff's working hours."""
    day_of_week = datetime.strptime(task_date_str, "%Y-%m-%d").date().weekday()
    wh = next((w for w in staff.working_hours if w.day_of_week == day_of_week), None)
    if not wh:
        return False
    return (
        _parse_time(wh.start_time) <= _parse_time(start_hhmm)
        and _parse_time(end_hhmm) <= _parse_time(wh.end_time)
    )


def _has_conflict(staff_id: int, start_str: str, end_str: str, db: Session) -> bool:
    """Rule 4 — True if the new time window overlaps any existing assignment."""
    new_start = _parse_dt(start_str)
    new_end   = _parse_dt(end_str)
    existing = (
        db.query(models.TaskAssignment)
        .filter(models.TaskAssignment.staff_id == staff_id)
        .all()
    )
    for a in existing:
        if new_start < _parse_dt(a.scheduled_end) and new_end > _parse_dt(a.scheduled_start):
            return True
    return False


def _find_flexible_slot(
    staff_id: int,
    window_start_str: str,
    window_end_str: str,
    duration_mins: int,
    date_str: str,
    db: Session,
):
    """
    Rule 8 — Find the earliest available slot within the flexible window.
    Returns (slot_start, slot_end) datetimes, or (None, None) if no slot fits.
    """
    window_start = _parse_dt(window_start_str)
    window_end   = _parse_dt(window_end_str)

    # Existing assignments on that day for this staff, sorted by start
    day_assignments = sorted(
        db.query(models.TaskAssignment)
        .filter(
            models.TaskAssignment.staff_id == staff_id,
            models.TaskAssignment.scheduled_start.like(f"{date_str}%"),
        )
        .all(),
        key=lambda a: a.scheduled_start,
    )

    slot_start = window_start
    slot_end   = slot_start + timedelta(minutes=duration_mins)

    while slot_end <= window_end:
        conflict = False
        for a in day_assignments:
            a_start = _parse_dt(a.scheduled_start)
            a_end   = _parse_dt(a.scheduled_end)
            if slot_start < a_end and slot_end > a_start:
                conflict  = True
                slot_start = a_end                           # jump past the conflicting block
                slot_end   = slot_start + timedelta(minutes=duration_mins)
                break
        if not conflict:
            return slot_start, slot_end

    return None, None


# ══════════════════════════════════════════════
# DB write helpers
# ══════════════════════════════════════════════

def _create_assignment(
    db: Session,
    task: models.Task,
    staff: models.Staff,
    scheduled_start: str,
    scheduled_end: str,
) -> None:
    """Persist an assignment and mark the task as assigned."""
    assignment = models.TaskAssignment(
        task_id         = task.id,
        staff_id        = staff.id,
        scheduled_start = scheduled_start,
        scheduled_end   = scheduled_end,
        assigned_at     = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        notes           = "Auto-assigned by engine",
    )
    db.add(assignment)
    task.is_assigned = True
    # Flush so subsequent conflict queries in the same run see this row
    db.flush()


def _create_alert(db: Session, task: models.Task, reason: str, details: str) -> None:
    """Create an admin alert (skip if one already exists for this task)."""
    if db.query(models.AdminAlert).filter(models.AdminAlert.task_id == task.id).first():
        return
    db.add(models.AdminAlert(
        task_id    = task.id,
        reason     = reason,
        details    = details,
        created_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
    ))


# ══════════════════════════════════════════════
# Main engine entry point
# ══════════════════════════════════════════════

def run_assignment_engine(db: Session) -> dict:
    """
    Run the full automatic staff assignment engine.

    Processing order per task:
      1. Sort tasks by priority (Rule 7)
      2. Filter staff by qualification (Rule 1)
      3. Remove staff on leave (Rule 3)
      4. Prefer default caregiver (Rule 5)
      5. Sort remaining staff by distance (Rule 6)
      6. For Fixed tasks  — check working hours + exact-time conflict (Rules 2, 4, 9)
         For Flexible tasks — find earliest free slot, check working hours (Rules 2, 4, 8)
      7. Assign or raise admin alert
    """

    # ── Rule 7: Load and sort by priority ─────
    tasks = db.query(models.Task).filter(models.Task.is_assigned == False).all()
    tasks.sort(
        key=lambda t: PRIORITY_ORDER.get(
            t.priority.value if hasattr(t.priority, "value") else t.priority, 99
        )
    )

    assigned_count = 0
    alert_count    = 0
    details        = []

    for task in tasks:
        task_date      = task.window_start[:10]   # "YYYY-MM-DD"
        win_start_hhmm = task.window_start[11:]   # "HH:MM"
        win_end_hhmm   = task.window_end[11:]     # "HH:MM"
        task_mode      = task.task_mode.value if hasattr(task.task_mode, "value") else task.task_mode

        # ── Rule 1: Qualification ──────────────
        qual_staff_ids = [
            r[0]
            for r in db.query(models.StaffQualification.staff_id)
            .filter(models.StaffQualification.qualification_id == task.required_qualification_id)
            .all()
        ]

        if not qual_staff_ids:
            _create_alert(db, task, "no_qualified_staff", "No staff holds the required qualification")
            alert_count += 1
            details.append({"task_id": task.id, "task_type": task.task_type, "status": "alert", "reason": "no_qualified_staff"})
            continue

        candidates = (
            db.query(models.Staff)
            .filter(models.Staff.id.in_(qual_staff_ids), models.Staff.is_active == True)
            .all()
        )

        if not candidates:
            _create_alert(db, task, "no_qualified_staff", "No active qualified staff found")
            alert_count += 1
            details.append({"task_id": task.id, "task_type": task.task_type, "status": "alert", "reason": "no_qualified_staff"})
            continue

        # ── Rule 3: Leave check ────────────────
        available = [s for s in candidates if not _is_on_leave(s, task_date)]

        if not available:
            _create_alert(db, task, "staff_on_leave", "All qualified staff are on planned leave")
            alert_count += 1
            details.append({"task_id": task.id, "task_type": task.task_type, "status": "alert", "reason": "staff_on_leave"})
            continue

        # ── Rules 5 + 6: Default caregiver first, then by distance ──
        default_id = task.patient.default_caregiver_id
        preferred  = [s for s in available if s.id == default_id]
        others     = [s for s in available if s.id != default_id]

        if task.latitude and task.longitude:
            others.sort(
                key=lambda s: (
                    _haversine_km(s.latitude, s.longitude, task.latitude, task.longitude)
                    if s.latitude and s.longitude
                    else float("inf")
                )
            )

        ordered = preferred + others

        # ── Try each candidate until one fits ──
        assigned    = False
        fail_reason = "schedule_conflict"

        for staff in ordered:

            if task_mode == "Fixed":
                # Rule 2 — Working hours
                if not _within_working_hours(staff, task_date, win_start_hhmm, win_end_hhmm):
                    fail_reason = "outside_working_hours"
                    continue

                # Rule 4 — Conflict check at exact window
                if _has_conflict(staff.id, task.window_start, task.window_end, db):
                    fail_reason = "schedule_conflict"
                    continue

                # Rule 9 — Assign at exact time
                _create_assignment(db, task, staff, task.window_start, task.window_end)
                assigned = True

            else:
                # Rule 8 — Find earliest free slot within window
                slot_start, slot_end = _find_flexible_slot(
                    staff.id, task.window_start, task.window_end,
                    task.duration_mins, task_date, db,
                )

                if slot_start is None:
                    fail_reason = "schedule_conflict"
                    continue

                # Rule 2 — Working hours on the found slot
                s_hhmm = slot_start.strftime("%H:%M")
                e_hhmm = slot_end.strftime("%H:%M")
                if not _within_working_hours(staff, task_date, s_hhmm, e_hhmm):
                    fail_reason = "outside_working_hours"
                    continue

                _create_assignment(
                    db, task, staff,
                    slot_start.strftime("%Y-%m-%d %H:%M"),
                    slot_end.strftime("%Y-%m-%d %H:%M"),
                )
                assigned = True

            if assigned:
                assigned_count += 1
                details.append({
                    "task_id"    : task.id,
                    "task_type"  : task.task_type,
                    "priority"   : task.priority.value if hasattr(task.priority, "value") else task.priority,
                    "task_mode"  : task_mode,
                    "status"     : "assigned",
                    "staff_id"   : staff.id,
                    "staff_name" : staff.full_name,
                    "scheduled_start": task.assignment.scheduled_start if task.assignment else None,
                    "scheduled_end"  : task.assignment.scheduled_end   if task.assignment else None,
                })
                break

        if not assigned:
            _create_alert(
                db, task, fail_reason,
                f"Checked {len(ordered)} qualified available staff — none could be assigned",
            )
            alert_count += 1
            details.append({
                "task_id"  : task.id,
                "task_type": task.task_type,
                "priority" : task.priority.value if hasattr(task.priority, "value") else task.priority,
                "status"   : "alert",
                "reason"   : fail_reason,
            })

    db.commit()

    return {
        "total_tasks_processed": len(tasks),
        "assigned"             : assigned_count,
        "alerts_created"       : alert_count,
        "details"              : details,
    }
