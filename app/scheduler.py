"""
scheduler.py — Automatic background scheduler for the assignment engine.

Default schedule: runs every day at 06:00 AM.
Change RUN_HOUR / RUN_MINUTE to adjust the time.
Change the trigger to 'interval' for repeated runs (e.g. every hour).
"""

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.database import SessionLocal
from app.engine import run_assignment_engine

logger = logging.getLogger(__name__)

# ── Schedule settings ─────────────────────────
# Option A (default): Run once a day at a fixed time
RUN_HOUR   = 6    # 06:00 AM
RUN_MINUTE = 0

# Option B: Run every N minutes (uncomment in start_scheduler below)
RUN_EVERY_MINUTES = 60   # every 1 hour
# ─────────────────────────────────────────────


def _run_engine_job():
    """Job function called by the scheduler."""
    logger.info("⏰ Scheduler: starting assignment engine run...")
    db = SessionLocal()
    try:
        result = run_assignment_engine(db)
        logger.info(
            f"✅ Scheduler run complete — "
            f"assigned: {result['assigned']}, "
            f"alerts: {result['alerts_created']}, "
            f"processed: {result['total_tasks_processed']}"
        )
    except Exception as e:
        logger.error(f"❌ Scheduler engine error: {e}")
        db.rollback()
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler:
    """
    Creates and starts the background scheduler.
    Call this once from main.py on app startup.
    """
    scheduler = BackgroundScheduler(timezone="UTC")

    # ── Option A: Fixed time every day ────────
    scheduler.add_job(
        _run_engine_job,
        trigger=CronTrigger(hour=RUN_HOUR, minute=RUN_MINUTE),
        id="daily_assignment_engine",
        name="Daily Staff Assignment Engine",
        replace_existing=True,
    )

    # ── Option B: Every N minutes (uncomment to use instead) ──
    # scheduler.add_job(
    #     _run_engine_job,
    #     trigger=IntervalTrigger(minutes=RUN_EVERY_MINUTES),
    #     id="interval_assignment_engine",
    #     name="Interval Staff Assignment Engine",
    #     replace_existing=True,
    # )

    scheduler.start()
    logger.info(f"📅 Scheduler started — engine runs daily at {RUN_HOUR:02d}:{RUN_MINUTE:02d} UTC")
    return scheduler
