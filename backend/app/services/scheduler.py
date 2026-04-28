from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.core.logging import get_logger
from app.db.session import SessionLocal
from app.services.sync_service import due_accounts, run_sync_for_account

scheduler = BackgroundScheduler()
logger = get_logger(__name__)


def scheduled_sync_tick() -> None:
    db = SessionLocal()
    try:
        accounts = due_accounts(db)
        logger.info("scheduler.tick.started", extra={"due_account_count": len(accounts)})
        for account in accounts:
            try:
                logger.info(
                    "scheduler.account_sync.started",
                    extra={"platform_account_id": account.id, "source_platform": account.source_platform},
                )
                run_sync_for_account(db, account.id, trigger_mode="scheduled")
            except Exception:
                logger.exception(
                    "scheduler.account_sync.failed",
                    extra={"platform_account_id": account.id, "source_platform": account.source_platform},
                )
        logger.info("scheduler.tick.completed", extra={"due_account_count": len(accounts)})
    finally:
        db.close()


def scheduled_email_sync_tick() -> None:
    if not settings.email_encryption_key:
        return
    db = SessionLocal()
    try:
        from app.services.email_sync_service import scheduled_email_sync_tick as _email_tick
        _email_tick(db)
    except Exception:
        logger.exception("scheduler.email_sync_tick.failed")
    finally:
        db.close()


def scheduled_outbox_process_tick() -> None:
    if not settings.email_encryption_key:
        return
    db = SessionLocal()
    try:
        from app.services.email_send_service import process_outbox_queue
        process_outbox_queue(db)
    except Exception:
        logger.exception("scheduler.outbox_process_tick.failed")
    finally:
        db.close()


def scheduled_reminder_generation_tick() -> None:
    if not settings.email_encryption_key or not settings.email_reminder_enabled:
        return
    db = SessionLocal()
    try:
        from app.services.email_send_service import send_travel_reminders
        send_travel_reminders(db, days_before=settings.email_reminder_days_before)
    except Exception:
        logger.exception("scheduler.reminder_generation_tick.failed")
    finally:
        db.close()


def start_scheduler() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        scheduled_sync_tick,
        "interval",
        minutes=settings.scheduler_poll_minutes,
        id="scheduled_sync_tick",
        replace_existing=True,
    )
    if settings.email_encryption_key:
        scheduler.add_job(
            scheduled_email_sync_tick,
            "interval",
            minutes=settings.email_sync_poll_minutes,
            id="scheduled_email_sync_tick",
            replace_existing=True,
        )
        scheduler.add_job(
            scheduled_outbox_process_tick,
            "interval",
            minutes=2,
            id="scheduled_outbox_process_tick",
            replace_existing=True,
        )
        if settings.email_reminder_enabled:
            scheduler.add_job(
                scheduled_reminder_generation_tick,
                "cron",
                hour=8,
                minute=0,
                id="scheduled_reminder_generation_tick",
                replace_existing=True,
            )
    scheduler.start()
    logger.info("scheduler.started", extra={"poll_minutes": settings.scheduler_poll_minutes})


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("scheduler.stopped")
