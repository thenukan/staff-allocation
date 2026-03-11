from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text,
    ForeignKey, DateTime, Enum, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class PriorityEnum(str, enum.Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
    critical = "Critical"


class TaskModeEnum(str, enum.Enum):
    fixed = "Fixed"
    flexible = "Flexible"


class AlertReasonEnum(str, enum.Enum):
    no_qualified_staff = "no_qualified_staff"
    no_available_staff = "no_available_staff"
    schedule_conflict = "schedule_conflict"
    outside_working_hours = "outside_working_hours"
    staff_on_leave = "staff_on_leave"


class RoleEnum(str, enum.Enum):
    admin = "admin"
    staff = "staff"
    patient = "patient"


# ──────────────────────────────────────────────
# Qualification
# ──────────────────────────────────────────────
class Qualification(Base):
    __tablename__ = "qualifications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    staff_qualifications = relationship("StaffQualification", back_populates="qualification")
    tasks = relationship("Task", back_populates="required_qualification")


# ──────────────────────────────────────────────
# Patient
# ──────────────────────────────────────────────
class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    sin_id = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(String(10), nullable=True)          # ISO date string
    address = Column(Text, nullable=True)
    phone = Column(String(30), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    medical_notes = Column(Text, nullable=True)
    default_caregiver_id = Column(Integer, ForeignKey("staff.id"), nullable=True)

    default_caregiver = relationship("Staff", foreign_keys=[default_caregiver_id])
    tasks = relationship("Task", back_populates="patient")


# ──────────────────────────────────────────────
# Staff
# ──────────────────────────────────────────────
class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=True)
    phone = Column(String(30), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)

    qualifications = relationship("StaffQualification", back_populates="staff")
    working_hours = relationship("StaffWorkingHours", back_populates="staff")
    leaves = relationship("StaffLeave", back_populates="staff")
    assignments = relationship("TaskAssignment", back_populates="staff")


# ──────────────────────────────────────────────
# Staff Qualifications (many-to-many)
# ──────────────────────────────────────────────
class StaffQualification(Base):
    __tablename__ = "staff_qualifications"
    __table_args__ = (UniqueConstraint("staff_id", "qualification_id"),)

    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    qualification_id = Column(Integer, ForeignKey("qualifications.id"), nullable=False)
    certified_date = Column(String(10), nullable=True)

    staff = relationship("Staff", back_populates="qualifications")
    qualification = relationship("Qualification", back_populates="staff_qualifications")


# ──────────────────────────────────────────────
# Staff Working Hours (per weekday)
# ──────────────────────────────────────────────
class StaffWorkingHours(Base):
    __tablename__ = "staff_working_hours"
    __table_args__ = (UniqueConstraint("staff_id", "day_of_week"),)

    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)   # 0=Mon … 6=Sun
    start_time = Column(String(5), nullable=False)  # "HH:MM"
    end_time = Column(String(5), nullable=False)    # "HH:MM"

    staff = relationship("Staff", back_populates="working_hours")


# ──────────────────────────────────────────────
# Staff Leave
# ──────────────────────────────────────────────
class StaffLeave(Base):
    __tablename__ = "staff_leave"

    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    leave_start = Column(String(10), nullable=False)   # ISO date
    leave_end = Column(String(10), nullable=False)     # ISO date
    reason = Column(String(200), nullable=True)

    staff = relationship("Staff", back_populates="leaves")


# ──────────────────────────────────────────────
# Task
# ──────────────────────────────────────────────
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    required_qualification_id = Column(Integer, ForeignKey("qualifications.id"), nullable=False)
    task_type = Column(String(100), nullable=False)
    task_details = Column(Text, nullable=True)
    window_start = Column(String(16), nullable=False)   # "YYYY-MM-DD HH:MM"
    window_end = Column(String(16), nullable=False)
    duration_mins = Column(Integer, nullable=False, default=30)
    priority = Column(Enum(PriorityEnum), nullable=False, default=PriorityEnum.medium)
    task_mode = Column(Enum(TaskModeEnum), nullable=False, default=TaskModeEnum.flexible)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_assigned = Column(Boolean, default=False)
    created_at = Column(String(19), nullable=True)

    patient = relationship("Patient", back_populates="tasks")
    required_qualification = relationship("Qualification", back_populates="tasks")
    assignment = relationship("TaskAssignment", back_populates="task", uselist=False)
    alert = relationship("AdminAlert", back_populates="task", uselist=False)


# ──────────────────────────────────────────────
# Task Assignment
# ──────────────────────────────────────────────
class TaskAssignment(Base):
    __tablename__ = "task_assignments"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), unique=True, nullable=False)
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=False)
    scheduled_start = Column(String(16), nullable=False)
    scheduled_end = Column(String(16), nullable=False)
    assigned_at = Column(String(19), nullable=True)
    notes = Column(Text, nullable=True)

    task = relationship("Task", back_populates="assignment")
    staff = relationship("Staff", back_populates="assignments")


# ──────────────────────────────────────────────
# Admin Alert
# ──────────────────────────────────────────────
class AdminAlert(Base):
    __tablename__ = "admin_alerts"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), unique=True, nullable=False)
    reason = Column(Enum(AlertReasonEnum), nullable=False)
    details = Column(Text, nullable=True)
    resolved = Column(Boolean, default=False)
    created_at = Column(String(19), nullable=True)

    task = relationship("Task", back_populates="alert")


# ──────────────────────────────────────────────
# User (Auth)
# ──────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(100), unique=True, nullable=False, index=True)
    email         = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role          = Column(Enum(RoleEnum), nullable=False, default=RoleEnum.staff)
    is_active     = Column(Boolean, default=True)
    # Optional links
    staff_id      = Column(Integer, ForeignKey("staff.id"),    nullable=True)
    patient_id    = Column(Integer, ForeignKey("patients.id"), nullable=True)

    linked_staff   = relationship("Staff",   foreign_keys=[staff_id])
    linked_patient = relationship("Patient", foreign_keys=[patient_id])
