from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.core.logging import bind_job_run_id, generate_request_id, get_logger, reset_job_run_id
from app.core.metrics import record_scheduler_job
from app.db.session import SessionLocal
from app.services.sync_service import due_accounts, run_sync_for_account

scheduler = BackgroundScheduler()
logger = get_logger(__name__)


def _start_job_context(job_name: str):
    job_run_id = f"{job_name}-{generate_request_id()}"
    token = bind_job_run_id(job_run_id)
    return job_run_id, token


def scheduled_sync_tick() -> None:
    job_run_id, token = _start_job_context("scheduled_sync_tick")
    db = SessionLocal()
    status = "success"
    try:
        accounts = due_accounts(db)
        logger.info("scheduler.tick.started", extra={"job_run_id": job_run_id, "due_account_count": len(accounts)})
        for account in accounts:
            try:
                logger.info(
                    "scheduler.account_sync.started",
                    extra={
                        "job_run_id": job_run_id,
                        "platform_account_id": account.id,
                        "source_platform": account.source_platform,
                    },
                )
                run_sync_for_account(db, account.id, trigger_mode="scheduled")
            except Exception:
                status = "partial_failed"
                logger.exception(
                    "scheduler.account_sync.failed",
                    extra={
                        "job_run_id": job_run_id,
                        "platform_account_id": account.id,
                        "source_platform": account.source_platform,
                    },
                )
        logger.info(
            "scheduler.tick.completed",
            extra={"job_run_id": job_run_id, "due_account_count": len(accounts), "status": status},
        )
    except Exception:
        status = "failed"
        logger.exception("scheduler.tick.failed", extra={"job_run_id": job_run_id, "status": status})
        raise
    finally:
        record_scheduler_job("scheduled_sync_tick", status)
        db.close()
        reset_job_run_id(token)


def scheduled_email_sync_tick() -> None:
    if not settings.email_encryption_key:
        return
    job_run_id, token = _start_job_context("scheduled_email_sync_tick")
    db = SessionLocal()
    status = "success"
    try:
        logger.info("scheduler.email_sync_tick.started", extra={"job_run_id": job_run_id})
        from app.services.email_sync_service import scheduled_email_sync_tick as _email_tick
        status = _email_tick(db)
    except Exception:
        status = "failed"
        logger.exception("scheduler.email_sync_tick.failed", extra={"job_run_id": job_run_id})
    finally:
        logger.info("scheduler.email_sync_tick.completed", extra={"job_run_id": job_run_id, "status": status})
        record_scheduler_job("scheduled_email_sync_tick", status)
        db.close()
        reset_job_run_id(token)


def scheduled_outbox_process_tick() -> None:
    if not settings.email_encryption_key:
        return
    job_run_id, token = _start_job_context("scheduled_outbox_process_tick")
    db = SessionLocal()
    status = "success"
    try:
        logger.info("scheduler.outbox_process_tick.started", extra={"job_run_id": job_run_id})
        from app.services.email_send_service import process_outbox_queue
        process_outbox_queue(db)
    except Exception:
        status = "failed"
        logger.exception("scheduler.outbox_process_tick.failed", extra={"job_run_id": job_run_id})
    finally:
        logger.info("scheduler.outbox_process_tick.completed", extra={"job_run_id": job_run_id, "status": status})
        record_scheduler_job("scheduled_outbox_process_tick", status)
        db.close()
        reset_job_run_id(token)


def scheduled_reminder_generation_tick() -> None:
    if not settings.email_encryption_key or not settings.email_reminder_enabled:
        return
    job_run_id, token = _start_job_context("scheduled_reminder_generation_tick")
    db = SessionLocal()
    status = "success"
    try:
        logger.info("scheduler.reminder_generation_tick.started", extra={"job_run_id": job_run_id})
        from app.services.email_send_service import send_travel_reminders
        send_travel_reminders(db, days_before=settings.email_reminder_days_before)
    except Exception:
        status = "failed"
        logger.exception("scheduler.reminder_generation_tick.failed", extra={"job_run_id": job_run_id})
    finally:
        logger.info("scheduler.reminder_generation_tick.completed", extra={"job_run_id": job_run_id, "status": status})
        record_scheduler_job("scheduled_reminder_generation_tick", status)
        db.close()
        reset_job_run_id(token)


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
