# 🏥 Healthcare Task Assignment System

An automated task scheduling and assignment engine for healthcare staff. Tasks are already  extracted from workload forms using AI now this system will be assigned to the most suitable staff member based on availability, qualifications, location, and priority.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [System Workflow](#system-workflow)
- [Task Information](#task-information)
- [Staff Information](#staff-information)
- [Assignment Rules](#assignment-rules)
- [Database Schema](#database-schema)
- [Failure Handling](#failure-handling)
- [Example](#example)

---

## Overview

This system automates the process of assigning healthcare tasks to staff by:

1. Receiving structured task data (extracted from forms via AI)
2. Running a rule-based assignment engine
3. Assigning the best available staff member to each task
4. Alerting admins when no suitable staff can be found

---

## Features

- ✅ Qualification-based filtering
- ✅ Working hours validation
- ✅ Leave schedule checking
- ✅ Schedule conflict detection
- ✅ Default caregiver preference
- ✅ Distance-based optimization
- ✅ Priority-ordered task processing
- ✅ Fixed & flexible task scheduling
- ✅ Admin alert system for unassignable tasks

---

## System Workflow

```
AI extracts task from workload form
        │
        ▼
Task stored in database
        │
        ▼
Assignment engine starts
        │
        ├─ Sort tasks by priority (Critical → High → Medium → Low)
        ├─ Check default caregiver
        ├─ Filter staff by qualification
        ├─ Check leave schedule
        ├─ Check working hours
        ├─ Check schedule conflicts
        ├─ Handle Fixed vs Flexible task mode
        │
        ▼
Choose best staff (closest available)
        │
        ▼
Assign task  OR  Notify admin
```

---

## Task Information

Each task contains the following fields:

| Field | Description |
|---|---|
| `SIN ID` | Unique patient identifier |
| `Task Type` | Type of service required (e.g. Insulin Injection) |
| `Task Details` | Full description of the task |
| `Start Time` | When the task should begin |
| `End Time` | When the task should end |
| `Latitude / Longitude` | Patient's location coordinates |
| `Priority` | `Low` / `Medium` / `High` / `Critical` |
| `Task Mode` | `Fixed` or `Flexible` |

### Task Modes

**Fixed Task**
- Start time cannot be changed
- Must be completed within the exact time window
- If no staff is available → admin is notified

```
Example: Medication at 09:00 AM sharp
```

**Flexible Task**
- Can be rescheduled within an allowed time window
- System finds the best available slot within that window

```
Example: Check blood pressure between 10:00 – 12:00
Staff free at 10:45 → assigned at 10:45
```

---

## Staff Information

Each staff member has the following attributes:

| Field | Description |
|---|---|
| `Staff ID` | Unique identifier |
| `Qualification` | One or more professional qualifications |
| `Working Hours` | Scheduled working hours per day |
| `Current Location` | GPS coordinates (latitude / longitude) |
| `Planned Leave` | Dates the staff member is unavailable |
| `Assigned Tasks` | Current task schedule |

---

## Assignment Rules

The engine applies the following rules in order:

### Rule 1 — Qualification
Staff must hold the required qualification for the task type.

### Rule 2 — Working Hours
The task time must fall within the staff member's working hours.

### Rule 3 — Leave Check
Staff cannot be assigned tasks during planned leave periods.

### Rule 4 — Schedule Conflict
Staff cannot have overlapping tasks. Each task must fit cleanly in their schedule.

### Rule 5 — Default Caregiver
If a default staff member is assigned to the patient and that staff is available, they should be assigned first.

### Rule 6 — Distance Optimization
When multiple staff members are available, the system assigns the closest one to reduce travel time.

### Rule 7 — Priority Handling
Tasks are processed in the following priority order:

```
1. Critical
2. High
3. Medium
4. Low
```

Higher priority tasks are evaluated and assigned before lower priority ones.

### Rule 8 — Flexible Task Scheduling
For flexible tasks, the system finds the best open slot within the task's allowed time window.

```
Allowed window:  10:00 – 12:00
Staff available: 10:45
Result:          Assign at 10:45
```

### Rule 9 — Fixed Task Enforcement
For fixed tasks, the start time cannot be changed. If no staff is available at the exact time, an admin alert is created.

---

## Database Schema

### Core Tables

| Table | Purpose |
|---|---|
| `patients` | Patient records including default caregiver and location |
| `staff` | Staff details and current location |
| `qualifications` | Available qualification types |
| `staff_qualifications` | Many-to-many: which staff hold which qualifications |
| `staff_working_hours` | Per-day working schedules |
| `staff_leave` | Planned leave periods |
| `tasks` | Task records with priority, mode, and time window |
| `task_assignments` | Final assignment records (staff → task, scheduled time) |
| `admin_alerts` | Log of unassignable tasks with failure reasons |

### Key Design Decisions

- `window_start` / `window_end` + `duration_mins` on tasks supports both Fixed and Flexible cleanly
- Separate `task_assignments` table keeps full assignment history (supports reassignment)
- `required_qualification_id` on tasks enables fast Rule 1 filtering
- `admin_alerts` table provides an auditable log for the admin dashboard

---

## Failure Handling

If no suitable staff member can be assigned to a task, the system:

1. Creates an entry in the `admin_alerts` table
2. Records the specific failure reason:

| Reason | Description |
|---|---|
| `no_qualified_staff` | No staff holds the required qualification |
| `no_available_staff` | All qualified staff are on leave or outside working hours |
| `schedule_conflict` | Qualified staff have overlapping tasks at the required time |
| `outside_working_hours` | Task falls outside all qualified staff's working hours |
| `staff_on_leave` | All qualified staff are on planned leave |

Admins can view and resolve alerts through the admin dashboard.

---

## Example

**Task:**

```
Patient:   P10234
Task:      Insulin Injection
Start:     09:00 AM
End:       09:10 AM
Location:  43.6532, -79.3832
Priority:  High
Mode:      Fixed
```

**Staff Evaluation:**

| Staff | Status | Reason |
|---|---|---|
| Staff A | ✅ Available | Qualified, no conflicts, within hours |
| Staff B | ❌ Unavailable | On planned leave |
| Staff C | ❌ Unavailable | Not qualified for insulin injection |

**Result:**

```
→ Task assigned to Staff A
```

---

## Notes

- The AI extraction step (form → structured task) is handled separately and feeds directly into this system
- The assignment engine is fully rule-based and deterministic — no AI is required for assignment logic
- All timestamps are stored in UTC
