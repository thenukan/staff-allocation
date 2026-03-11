from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class PriorityEnum(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
    critical = "Critical"


class TaskModeEnum(str, Enum):
    fixed = "Fixed"
    flexible = "Flexible"


class AlertReasonEnum(str, Enum):
    no_qualified_staff = "no_qualified_staff"
    no_available_staff = "no_available_staff"
    schedule_conflict = "schedule_conflict"
    outside_working_hours = "outside_working_hours"
    staff_on_leave = "staff_on_leave"


# ──────────────────────────────────────────────
# Qualification
# ──────────────────────────────────────────────
class QualificationBase(BaseModel):
    name: str
    description: Optional[str] = None

class QualificationCreate(QualificationBase):
    pass

class QualificationOut(QualificationBase):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Patient
# ──────────────────────────────────────────────
class PatientBase(BaseModel):
    sin_id: str
    full_name: str
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    medical_notes: Optional[str] = None
    default_caregiver_id: Optional[int] = None

class PatientCreate(PatientBase):
    pass

class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    medical_notes: Optional[str] = None
    default_caregiver_id: Optional[int] = None

class PatientOut(PatientBase):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Staff
# ──────────────────────────────────────────────
class StaffBase(BaseModel):
    staff_id: str
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: bool = True

class StaffCreate(StaffBase):
    pass

class StaffUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: Optional[bool] = None

class StaffOut(StaffBase):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Staff Qualification
# ──────────────────────────────────────────────
class StaffQualificationCreate(BaseModel):
    staff_id: int
    qualification_id: int
    certified_date: Optional[str] = None

class StaffQualificationOut(StaffQualificationCreate):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Staff Working Hours
# ──────────────────────────────────────────────
class WorkingHoursCreate(BaseModel):
    staff_id: int
    day_of_week: int = Field(..., ge=0, le=6, description="0=Monday, 6=Sunday")
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")

class WorkingHoursOut(WorkingHoursCreate):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Staff Leave
# ──────────────────────────────────────────────
class StaffLeaveCreate(BaseModel):
    staff_id: int
    leave_start: str
    leave_end: str
    reason: Optional[str] = None

class StaffLeaveOut(StaffLeaveCreate):
    id: int
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Task
# ──────────────────────────────────────────────
class TaskBase(BaseModel):
    patient_id: int
    required_qualification_id: int
    task_type: str
    task_details: Optional[str] = None
    window_start: str = Field(..., description="YYYY-MM-DD HH:MM")
    window_end: str = Field(..., description="YYYY-MM-DD HH:MM")
    duration_mins: int = 30
    priority: PriorityEnum = PriorityEnum.medium
    task_mode: TaskModeEnum = TaskModeEnum.flexible
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    task_details: Optional[str] = None
    window_start: Optional[str] = None
    window_end: Optional[str] = None
    duration_mins: Optional[int] = None
    priority: Optional[PriorityEnum] = None
    task_mode: Optional[TaskModeEnum] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class TaskOut(TaskBase):
    id: int
    is_assigned: bool
    created_at: Optional[str] = None
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Task Assignment
# ──────────────────────────────────────────────
class TaskAssignmentCreate(BaseModel):
    task_id: int
    staff_id: int
    scheduled_start: str
    scheduled_end: str
    notes: Optional[str] = None

class TaskAssignmentOut(TaskAssignmentCreate):
    id: int
    assigned_at: Optional[str] = None
    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# Admin Alert
# ──────────────────────────────────────────────
class AdminAlertCreate(BaseModel):
    task_id: int
    reason: AlertReasonEnum
    details: Optional[str] = None

class AdminAlertOut(AdminAlertCreate):
    id: int
    resolved: bool
    created_at: Optional[str] = None
    model_config = {"from_attributes": True}
