"""
seed.py — Populates the SQLite database with realistic mock data.
Run once after the app has been started at least once (tables must exist).

Usage:
    python seed.py
"""

from app.database import SessionLocal, engine, Base
from app import models
from datetime import datetime

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

NOW = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def seed_qualifications():
    qualifications = [
        {"name": "Registered Nurse (RN)", "description": "Licensed to perform nursing duties including medication administration"},
        {"name": "Personal Support Worker (PSW)", "description": "Provides personal care and support to patients"},
        {"name": "Physiotherapist (PT)", "description": "Rehabilitation and physical therapy"},
        {"name": "Occupational Therapist (OT)", "description": "Helps patients with daily activities and adaptive skills"},
        {"name": "Insulin Injection Certified", "description": "Certified to administer insulin injections"},
        {"name": "Wound Care Specialist", "description": "Trained in advanced wound assessment and care"},
        {"name": "Palliative Care Nurse", "description": "Specialized in end-of-life comfort care"},
        {"name": "Mental Health Worker", "description": "Supports patients with mental health conditions"},
    ]
    objs = []
    for q in qualifications:
        exists = db.query(models.Qualification).filter(models.Qualification.name == q["name"]).first()
        if not exists:
            obj = models.Qualification(**q)
            db.add(obj)
            objs.append(obj)
    db.commit()
    print(f"  ✓ {len(objs)} qualifications seeded")


def seed_staff():
    staff_data = [
        {
            "staff_id": "STAFF-001",
            "full_name": "Emily Carter",
            "email": "emily.carter@healthcare.ca",
            "phone": "416-555-0101",
            "latitude": 43.6532,
            "longitude": -79.3832,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-002",
            "full_name": "James Okafor",
            "email": "james.okafor@healthcare.ca",
            "phone": "416-555-0102",
            "latitude": 43.6610,
            "longitude": -79.3900,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-003",
            "full_name": "Mei Lin",
            "email": "mei.lin@healthcare.ca",
            "phone": "416-555-0103",
            "latitude": 43.6480,
            "longitude": -79.3750,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-004",
            "full_name": "David Singh",
            "email": "david.singh@healthcare.ca",
            "phone": "416-555-0104",
            "latitude": 43.6700,
            "longitude": -79.4000,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-005",
            "full_name": "Sarah Tremblay",
            "email": "sarah.tremblay@healthcare.ca",
            "phone": "416-555-0105",
            "latitude": 43.6550,
            "longitude": -79.3600,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-006",
            "full_name": "Ahmed Hassan",
            "email": "ahmed.hassan@healthcare.ca",
            "phone": "416-555-0106",
            "latitude": 43.6400,
            "longitude": -79.4100,
            "is_active": True,
        },
        {
            "staff_id": "STAFF-007",
            "full_name": "Laura Williams",
            "email": "laura.williams@healthcare.ca",
            "phone": "416-555-0107",
            "latitude": 43.6590,
            "longitude": -79.3870,
            "is_active": False,  # Inactive staff
        },
    ]
    created = 0
    for s in staff_data:
        exists = db.query(models.Staff).filter(models.Staff.staff_id == s["staff_id"]).first()
        if not exists:
            db.add(models.Staff(**s))
            created += 1
    db.commit()
    print(f"  ✓ {created} staff members seeded")


def seed_staff_qualifications():
    # Map staff_id string → qual name → certified date
    mappings = [
        ("STAFF-001", "Registered Nurse (RN)", "2019-05-01"),
        ("STAFF-001", "Insulin Injection Certified", "2020-01-15"),
        ("STAFF-001", "Wound Care Specialist", "2021-03-10"),
        ("STAFF-002", "Personal Support Worker (PSW)", "2018-08-20"),
        ("STAFF-002", "Physiotherapist (PT)", "2020-06-01"),
        ("STAFF-003", "Registered Nurse (RN)", "2017-11-01"),
        ("STAFF-003", "Palliative Care Nurse", "2022-02-14"),
        ("STAFF-004", "Personal Support Worker (PSW)", "2019-03-01"),
        ("STAFF-004", "Mental Health Worker", "2021-07-01"),
        ("STAFF-005", "Registered Nurse (RN)", "2020-09-01"),
        ("STAFF-005", "Insulin Injection Certified", "2021-01-10"),
        ("STAFF-006", "Occupational Therapist (OT)", "2018-05-15"),
        ("STAFF-006", "Physiotherapist (PT)", "2019-04-20"),
        ("STAFF-007", "Registered Nurse (RN)", "2016-06-01"),
    ]
    created = 0
    for staff_code, qual_name, cert_date in mappings:
        staff = db.query(models.Staff).filter(models.Staff.staff_id == staff_code).first()
        qual = db.query(models.Qualification).filter(models.Qualification.name == qual_name).first()
        if staff and qual:
            exists = db.query(models.StaffQualification).filter(
                models.StaffQualification.staff_id == staff.id,
                models.StaffQualification.qualification_id == qual.id,
            ).first()
            if not exists:
                db.add(models.StaffQualification(
                    staff_id=staff.id,
                    qualification_id=qual.id,
                    certified_date=cert_date,
                ))
                created += 1
    db.commit()
    print(f"  ✓ {created} staff qualifications seeded")


def seed_working_hours():
    # (staff_id_str, day_of_week, start, end)
    # Day: 0=Mon .. 6=Sun
    schedules = [
        # Emily — Mon-Fri 08:00–17:00
        *[("STAFF-001", d, "08:00", "17:00") for d in range(5)],
        # James — Mon-Sat 07:00–15:00
        *[("STAFF-002", d, "07:00", "15:00") for d in range(6)],
        # Mei — Mon-Fri 10:00–19:00
        *[("STAFF-003", d, "10:00", "19:00") for d in range(5)],
        # David — Tue-Sat 09:00–18:00
        *[("STAFF-004", d, "09:00", "18:00") for d in range(1, 6)],
        # Sarah — Mon-Fri 06:00–14:00
        *[("STAFF-005", d, "06:00", "14:00") for d in range(5)],
        # Ahmed — Mon-Fri 13:00–21:00
        *[("STAFF-006", d, "13:00", "21:00") for d in range(5)],
        # Laura — Mon-Wed 08:00–16:00 (inactive but has hours)
        *[("STAFF-007", d, "08:00", "16:00") for d in range(3)],
    ]
    created = 0
    for staff_code, day, start, end in schedules:
        staff = db.query(models.Staff).filter(models.Staff.staff_id == staff_code).first()
        if staff:
            exists = db.query(models.StaffWorkingHours).filter(
                models.StaffWorkingHours.staff_id == staff.id,
                models.StaffWorkingHours.day_of_week == day,
            ).first()
            if not exists:
                db.add(models.StaffWorkingHours(
                    staff_id=staff.id,
                    day_of_week=day,
                    start_time=start,
                    end_time=end,
                ))
                created += 1
    db.commit()
    print(f"  ✓ {created} working hour records seeded")


def seed_staff_leaves():
    leaves = [
        ("STAFF-002", "2026-03-10", "2026-03-14", "Annual leave"),
        ("STAFF-003", "2026-03-20", "2026-03-22", "Medical leave"),
        ("STAFF-006", "2026-04-01", "2026-04-05", "Personal leave"),
    ]
    created = 0
    for staff_code, start, end, reason in leaves:
        staff = db.query(models.Staff).filter(models.Staff.staff_id == staff_code).first()
        if staff:
            exists = db.query(models.StaffLeave).filter(
                models.StaffLeave.staff_id == staff.id,
                models.StaffLeave.leave_start == start,
            ).first()
            if not exists:
                db.add(models.StaffLeave(
                    staff_id=staff.id,
                    leave_start=start,
                    leave_end=end,
                    reason=reason,
                ))
                created += 1
    db.commit()
    print(f"  ✓ {created} leave records seeded")


def seed_patients():
    patients_data = [
        {
            "sin_id": "P10001",
            "full_name": "Margaret Thompson",
            "date_of_birth": "1942-04-15",
            "address": "12 Maple Street, Toronto, ON M5A 1A1",
            "phone": "416-555-2001",
            "latitude": 43.6540,
            "longitude": -79.3820,
            "medical_notes": "Type 2 diabetes, requires daily insulin. Allergic to penicillin.",
            "default_caregiver_staff_id": "STAFF-001",
        },
        {
            "sin_id": "P10002",
            "full_name": "Robert Chen",
            "date_of_birth": "1955-11-22",
            "address": "45 Oak Avenue, Toronto, ON M6G 2B3",
            "phone": "416-555-2002",
            "latitude": 43.6600,
            "longitude": -79.4050,
            "medical_notes": "Post-hip replacement. Requires physiotherapy 3x per week.",
            "default_caregiver_staff_id": "STAFF-002",
        },
        {
            "sin_id": "P10003",
            "full_name": "Dorothy Patel",
            "date_of_birth": "1938-07-08",
            "address": "78 Birch Lane, Scarborough, ON M1K 3E5",
            "phone": "416-555-2003",
            "latitude": 43.6750,
            "longitude": -79.2700,
            "medical_notes": "Palliative care patient. Comfort measures only. Pain management required.",
            "default_caregiver_staff_id": "STAFF-003",
        },
        {
            "sin_id": "P10004",
            "full_name": "William Osei",
            "date_of_birth": "1960-02-28",
            "address": "200 Elm Drive, North York, ON M2N 4P8",
            "phone": "416-555-2004",
            "latitude": 43.7600,
            "longitude": -79.4100,
            "medical_notes": "Schizophrenia — stable on medication. Daily wellness checks required.",
            "default_caregiver_staff_id": "STAFF-004",
        },
        {
            "sin_id": "P10005",
            "full_name": "Helen Nguyen",
            "date_of_birth": "1948-09-14",
            "address": "33 Cedar Crescent, Etobicoke, ON M8Z 2S6",
            "phone": "416-555-2005",
            "latitude": 43.6200,
            "longitude": -79.5200,
            "medical_notes": "Chronic wound on left leg. Wound dressing changes every 2 days.",
            "default_caregiver_staff_id": "STAFF-001",
        },
        {
            "sin_id": "P10006",
            "full_name": "George Leblanc",
            "date_of_birth": "1972-05-30",
            "address": "91 Pine Road, Mississauga, ON L5B 1M2",
            "phone": "905-555-2006",
            "latitude": 43.5890,
            "longitude": -79.6400,
            "medical_notes": "Occupational therapy needed post-stroke. Left-side weakness.",
            "default_caregiver_staff_id": "STAFF-006",
        },
        {
            "sin_id": "P10007",
            "full_name": "Alice Fernandez",
            "date_of_birth": "1985-12-01",
            "address": "15 Walnut Way, Toronto, ON M4E 3K9",
            "phone": "416-555-2007",
            "latitude": 43.6700,
            "longitude": -79.3000,
            "medical_notes": "Post-partum depression. Mental health support visits weekly.",
            "default_caregiver_staff_id": "STAFF-004",
        },
        {
            "sin_id": "P10008",
            "full_name": "Charles Bouchard",
            "date_of_birth": "1930-03-19",
            "address": "8 Spruce Place, York, ON M6M 2W4",
            "phone": "416-555-2008",
            "latitude": 43.6900,
            "longitude": -79.4700,
            "medical_notes": "Dementia — moderate stage. Personal support and safety monitoring needed.",
            "default_caregiver_staff_id": "STAFF-002",
        },
        {
            "sin_id": "P10009",
            "full_name": "Patricia Morrison",
            "date_of_birth": "1963-08-25",
            "address": "102 Aspen Blvd, Brampton, ON L6T 1A4",
            "phone": "905-555-2009",
            "latitude": 43.7315,
            "longitude": -79.7624,
            "medical_notes": "COPD — oxygen therapy at home. Requires nursing assessment twice weekly.",
            "default_caregiver_staff_id": "STAFF-005",
        },
        {
            "sin_id": "P10010",
            "full_name": "Thomas Kawamoto",
            "date_of_birth": "1950-06-11",
            "address": "67 Willow Street, Toronto, ON M5R 1B8",
            "phone": "416-555-2010",
            "latitude": 43.6683,
            "longitude": -79.4000,
            "medical_notes": "Type 1 diabetes. Requires insulin injection twice daily.",
            "default_caregiver_staff_id": "STAFF-001",
        },
        {
            "sin_id": "P10011",
            "full_name": "Sandra Kowalski",
            "date_of_birth": "1978-01-07",
            "address": "320 Hazel Ave, Toronto, ON M4J 4E1",
            "phone": "416-555-2011",
            "latitude": 43.6817,
            "longitude": -79.3404,
            "medical_notes": "Recently diagnosed with MS. Physiotherapy and occupational therapy required.",
            "default_caregiver_staff_id": "STAFF-002",
        },
        {
            "sin_id": "P10012",
            "full_name": "Frank Delacroix",
            "date_of_birth": "1945-10-03",
            "address": "54 Sycamore St, Scarborough, ON M1L 2E8",
            "phone": "416-555-2012",
            "latitude": 43.7100,
            "longitude": -79.2900,
            "medical_notes": "End-stage renal disease. Palliative care engaged. Comfort and pain management.",
            "default_caregiver_staff_id": "STAFF-003",
        },
    ]

    created = 0
    for p in patients_data:
        exists = db.query(models.Patient).filter(models.Patient.sin_id == p["sin_id"]).first()
        if not exists:
            caregiver_staff_id = p.pop("default_caregiver_staff_id", None)
            caregiver = None
            if caregiver_staff_id:
                caregiver = db.query(models.Staff).filter(models.Staff.staff_id == caregiver_staff_id).first()
            patient = models.Patient(**p, default_caregiver_id=caregiver.id if caregiver else None)
            db.add(patient)
            created += 1
    db.commit()
    print(f"  ✓ {created} patients seeded")


def seed_tasks():
    task_data = [
        {
            "patient_sin": "P10001",
            "qual_name": "Insulin Injection Certified",
            "task_type": "Insulin Injection",
            "task_details": "Administer 10 units of NovoRapid. Check blood sugar pre/post injection.",
            "window_start": "2026-03-12 09:00",
            "window_end": "2026-03-12 09:15",
            "duration_mins": 15,
            "priority": "High",
            "task_mode": "Fixed",
        },
        {
            "patient_sin": "P10002",
            "qual_name": "Physiotherapist (PT)",
            "task_type": "Physiotherapy Session",
            "task_details": "30-minute mobility exercises targeting hip flexors and abductors.",
            "window_start": "2026-03-12 10:00",
            "window_end": "2026-03-12 12:00",
            "duration_mins": 30,
            "priority": "Medium",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10003",
            "qual_name": "Palliative Care Nurse",
            "task_type": "Pain Assessment",
            "task_details": "Evaluate pain levels and adjust comfort measures. Administer prescribed analgesics if required.",
            "window_start": "2026-03-12 08:00",
            "window_end": "2026-03-12 08:30",
            "duration_mins": 30,
            "priority": "Critical",
            "task_mode": "Fixed",
        },
        {
            "patient_sin": "P10004",
            "qual_name": "Mental Health Worker",
            "task_type": "Wellness Check",
            "task_details": "Daily mental health wellness check. Ensure medication compliance.",
            "window_start": "2026-03-12 11:00",
            "window_end": "2026-03-12 13:00",
            "duration_mins": 30,
            "priority": "Medium",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10005",
            "qual_name": "Wound Care Specialist",
            "task_type": "Wound Dressing Change",
            "task_details": "Clean wound site, apply fresh dressing, assess healing progress.",
            "window_start": "2026-03-12 09:30",
            "window_end": "2026-03-12 10:30",
            "duration_mins": 45,
            "priority": "High",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10006",
            "qual_name": "Occupational Therapist (OT)",
            "task_type": "Occupational Therapy",
            "task_details": "Daily living skills training. Focus on left hand grip and self-care routines.",
            "window_start": "2026-03-12 14:00",
            "window_end": "2026-03-12 16:00",
            "duration_mins": 60,
            "priority": "Medium",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10007",
            "qual_name": "Mental Health Worker",
            "task_type": "Mental Health Support Visit",
            "task_details": "Weekly mental health support session. Assess mood and coping strategies.",
            "window_start": "2026-03-12 15:00",
            "window_end": "2026-03-12 16:00",
            "duration_mins": 60,
            "priority": "Low",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10008",
            "qual_name": "Personal Support Worker (PSW)",
            "task_type": "Personal Care Assistance",
            "task_details": "Morning personal care — bathing, dressing, meal preparation assistance.",
            "window_start": "2026-03-12 07:30",
            "window_end": "2026-03-12 09:30",
            "duration_mins": 60,
            "priority": "High",
            "task_mode": "Fixed",
        },
        {
            "patient_sin": "P10009",
            "qual_name": "Registered Nurse (RN)",
            "task_type": "Nursing Assessment",
            "task_details": "Respiratory assessment, oxygen saturation check, medication review.",
            "window_start": "2026-03-12 10:00",
            "window_end": "2026-03-12 12:00",
            "duration_mins": 45,
            "priority": "High",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10010",
            "qual_name": "Insulin Injection Certified",
            "task_type": "Insulin Injection (Morning)",
            "task_details": "Morning insulin — 20 units Lantus. Blood glucose monitoring required.",
            "window_start": "2026-03-12 07:00",
            "window_end": "2026-03-12 07:15",
            "duration_mins": 15,
            "priority": "Critical",
            "task_mode": "Fixed",
        },
        {
            "patient_sin": "P10010",
            "qual_name": "Insulin Injection Certified",
            "task_type": "Insulin Injection (Evening)",
            "task_details": "Evening insulin — 10 units NovoRapid. Blood glucose monitoring required.",
            "window_start": "2026-03-12 18:00",
            "window_end": "2026-03-12 18:15",
            "duration_mins": 15,
            "priority": "Critical",
            "task_mode": "Fixed",
        },
        {
            "patient_sin": "P10011",
            "qual_name": "Physiotherapist (PT)",
            "task_type": "Physiotherapy — MS Management",
            "task_details": "Strength and balance exercises. Focus on gait and fall prevention.",
            "window_start": "2026-03-12 11:00",
            "window_end": "2026-03-12 13:00",
            "duration_mins": 60,
            "priority": "Medium",
            "task_mode": "Flexible",
        },
        {
            "patient_sin": "P10012",
            "qual_name": "Palliative Care Nurse",
            "task_type": "Palliative Comfort Care",
            "task_details": "Comfort assessment, symptom management, family support coordination.",
            "window_start": "2026-03-12 10:00",
            "window_end": "2026-03-12 11:00",
            "duration_mins": 60,
            "priority": "Critical",
            "task_mode": "Fixed",
        },
    ]

    created = 0
    for t in task_data:
        patient = db.query(models.Patient).filter(models.Patient.sin_id == t["patient_sin"]).first()
        qual = db.query(models.Qualification).filter(models.Qualification.name == t["qual_name"]).first()
        if patient and qual:
            task = models.Task(
                patient_id=patient.id,
                required_qualification_id=qual.id,
                task_type=t["task_type"],
                task_details=t["task_details"],
                window_start=t["window_start"],
                window_end=t["window_end"],
                duration_mins=t["duration_mins"],
                priority=t["priority"],
                task_mode=t["task_mode"],
                latitude=patient.latitude,
                longitude=patient.longitude,
                created_at=NOW,
            )
            db.add(task)
            created += 1
    db.commit()
    print(f"  ✓ {created} tasks seeded")


if __name__ == "__main__":
    print("\n🌱 Seeding database...")
    seed_qualifications()
    seed_staff()
    seed_staff_qualifications()
    seed_working_hours()
    seed_staff_leaves()
    seed_patients()
    seed_tasks()
    db.close()
    print("\n✅ Database seeded successfully!")
    print("   Run: uvicorn app.main:app --reload")
    print("   Docs: http://127.0.0.1:8000/docs\n")
