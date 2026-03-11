from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.routers import patients, staff, qualifications, tasks, assignments, alerts, assign
from app.routers import auth as auth_router
from app.scheduler import start_scheduler

# Create all tables on startup
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──
    scheduler = start_scheduler()
    yield
    # ── Shutdown ──
    scheduler.shutdown()


app = FastAPI(
    title="Healthcare Staff Allocation API",
    description=(
        "Automated task scheduling and assignment engine for healthcare staff. "
        "Tasks are assigned to the most suitable staff member based on "
        "availability, qualifications, location, and priority."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(patients.router)
app.include_router(staff.router)
app.include_router(qualifications.router)
app.include_router(tasks.router)
app.include_router(assignments.router)
app.include_router(alerts.router)
app.include_router(assign.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Healthcare Staff Allocation API is running"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
