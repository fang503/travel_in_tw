from __future__ import annotations

import hashlib
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
import shutil
from typing import Any

from sqlalchemy import and_, delete, desc, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.logging import get_logger
from app.models import (
    AuditLog,
    ImportBatch,
    ImportException,
    ImportFileAnalysis,
    Order,
    OrderChangeLog,
    OrderFlight,
    OrderFulfillment,
    OrderTraveler,
    PlatformAccount,
    TaskRun,
    User,
)
from app.schemas.dashboard import DashboardMetric, DashboardOverviewResponse
from app.schemas.import_file import ImportFileRead
from app.services.auth_service import hash_password, is_password_hash
from app.services.import_preprocess_service import analyze_import_file
from app.services.order_structuring import STRUCTURED_ORDER_FIELDS, StructuredOrderData, extract_structured_order_data
from app.services.parsers import NormalizedOrder, ParsedException, parse_platform_file

TRACKED_FIELDS = [
    "supplier_order_id",
    "customer_name",
    "phone",
    "email",
    "product_name",
    "product_code",
    "travel_date",
    "pax",
    "amount",
    "currency",
    "status",
    "booked_at",
    "remarks",
    *STRUCTURED_ORDER_FIELDS,
]
logger = get_logger(__name__)


def bootstrap_defaults(db: Session) -> None:
    admin = db.scalar(select(User).where(User.username == settings.initial_admin_username))
    if admin is None:
        logger.info("bootstrap.admin_creating", extra={"username": settings.initial_admin_username})
        db.add(
            User(
                username=settings.initial_admin_username,
                full_name=settings.initial_admin_full_name,
                password_hash=hash_password(settings.initial_admin_password),
                role="admin",
                is_active=True,
                last_password_changed_at=datetime.utcnow(),
            )
        )
        db.commit()
        logger.info("bootstrap.admin_created", extra={"username": settings.initial_admin_username})
        return

    if not is_password_hash(admin.password_hash):
        logger.info("bootstrap.admin_password_upgrading", extra={"username": admin.username})
        admin.password_hash = hash_password(settings.initial_admin_password)
        db.commit()
        logger.info("bootstrap.admin_password_upgraded", extra={"username": admin.username})


def list_platform_accounts(
    db: Session,
    *,
    accessible_platform_account_ids: list[int] | None = None,
) -> list[PlatformAccount]:
    stmt = select(PlatformAccount).order_by(PlatformAccount.id.desc())
    if accessible_platform_account_ids is not None:
        if not accessible_platform_account_ids:
            return []
        stmt = stmt.where(PlatformAccount.id.in_(accessible_platform_account_ids))
    return list(db.scalars(stmt))


def create_platform_account(db: Session, payload: dict[str, Any]) -> PlatformAccount:
    account = PlatformAccount(**payload)
    db.add(account)
    db.flush()
    db.add(
        AuditLog(
            actor="system",
            action="create_platform_account",
            target_type="platform_account",
            target_id=str(account.id),
            detail=payload,
            message=f"创建平台账号 {account.name}",
        )
    )
    db.commit()
    db.refresh(account)
    logger.info(
        "platform_account.created",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "import_dir": account.import_dir,
        },
    )
    return account


def update_platform_account(db: Session, platform_account_id: int, payload: dict[str, Any]) -> PlatformAccount:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    for key, value in payload.items():
        setattr(account, key, value)

    db.add(
        AuditLog(
            actor="system",
            action="update_platform_account",
            target_type="platform_account",
            target_id=str(account.id),
            detail=payload,
            message=f"更新平台账号 {account.name}",
        )
    )
    db.commit()
    db.refresh(account)
    logger.info(
        "platform_account.updated",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "import_dir": account.import_dir,
        },
    )
    return account


def delete_platform_account(db: Session, platform_account_id: int) -> None:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    db.execute(delete(ImportException).where(ImportException.platform_account_id == platform_account_id))
    db.execute(delete(ImportBatch).where(ImportBatch.platform_account_id == platform_account_id))
    db.execute(delete(ImportFileAnalysis).where(ImportFileAnalysis.platform_account_id == platform_account_id))
    db.execute(delete(TaskRun).where(TaskRun.platform_account_id == platform_account_id))
    db.execute(delete(OrderTraveler).where(OrderTraveler.order_id.in_(select(Order.id).where(Order.platform_account_id == platform_account_id))))
    db.execute(delete(OrderFlight).where(OrderFlight.order_id.in_(select(Order.id).where(Order.platform_account_id == platform_account_id))))
    db.execute(delete(OrderFulfillment).where(OrderFulfillment.order_id.in_(select(Order.id).where(Order.platform_account_id == platform_account_id))))
    db.execute(delete(Order).where(Order.platform_account_id == platform_account_id))
    db.add(
        AuditLog(
            actor="system",
            action="delete_platform_account",
            target_type="platform_account",
            target_id=str(account.id),
            detail={"name": account.name, "source_platform": account.source_platform},
            message=f"删除平台账号 {account.name}",
        )
    )
    db.delete(account)
    db.commit()
    logger.info(
        "platform_account.deleted",
        extra={
            "platform_account_id": platform_account_id,
            "source_platform": account.source_platform,
            "account_name": account.name,
        },
    )


def list_orders(
    db: Session,
    limit: int = 500,
    *,
    accessible_platform_account_ids: list[int] | None = None,
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    booked_date_from: date | None = None,
    booked_date_to: date | None = None,
    travel_date_from: date | None = None,
    travel_date_to: date | None = None,
) -> list[Order]:
    stmt = select(Order).options(
        selectinload(Order.travelers),
        selectinload(Order.flights),
        selectinload(Order.fulfillment),
    )

    if accessible_platform_account_ids is not None:
        if not accessible_platform_account_ids:
            return []
        stmt = stmt.where(Order.platform_account_id.in_(accessible_platform_account_ids))

    if platform_account_id is not None:
        stmt = stmt.where(Order.platform_account_id == platform_account_id)

    if source_platform:
        stmt = stmt.where(Order.source_platform.ilike(source_platform.strip()))

    if status:
        stmt = stmt.where(Order.status.ilike(status.strip()))

    if keyword:
        search = f"%{keyword.strip()}%"
        stmt = stmt.where(
            or_(
                Order.platform_order_id.ilike(search),
                Order.supplier_order_id.ilike(search),
                Order.customer_name.ilike(search),
                Order.customer_nationality.ilike(search),
                Order.phone.ilike(search),
                Order.email.ilike(search),
                Order.product_name.ilike(search),
                Order.product_code.ilike(search),
                Order.package_name.ilike(search),
                Order.service_type.ilike(search),
                Order.service_direction.ilike(search),
                Order.airport_code.ilike(search),
                Order.airport_name.ilike(search),
                Order.flight_number.ilike(search),
                Order.contact_value.ilike(search),
                Order.visa_option.ilike(search),
                Order.source_file_name.ilike(search),
                Order.status.ilike(search),
                Order.remarks.ilike(search),
            )
        )

    if booked_date_from:
        stmt = stmt.where(Order.booked_at >= datetime.combine(booked_date_from, time.min))

    if booked_date_to:
        stmt = stmt.where(Order.booked_at < datetime.combine(booked_date_to + timedelta(days=1), time.min))

    if travel_date_from:
        stmt = stmt.where(Order.travel_date >= travel_date_from)

    if travel_date_to:
        stmt = stmt.where(Order.travel_date <= travel_date_to)

    stmt = stmt.order_by(desc(Order.updated_at)).limit(limit)
    return list(db.scalars(stmt))


def list_batches(db: Session, limit: int = 100, platform_account_id: int | None = None) -> list[ImportBatch]:
    stmt = select(ImportBatch)
    if platform_account_id is not None:
        stmt = stmt.where(ImportBatch.platform_account_id == platform_account_id)
    return list(db.scalars(stmt.order_by(desc(ImportBatch.created_at)).limit(limit)))


def list_exceptions(db: Session, limit: int = 100, platform_account_id: int | None = None) -> list[ImportException]:
    stmt = select(ImportException)
    if platform_account_id is not None:
        stmt = stmt.where(ImportException.platform_account_id == platform_account_id)
    return list(db.scalars(stmt.order_by(desc(ImportException.created_at)).limit(limit)))


def update_import_exception_status(
    db: Session,
    exception_id: int,
    *,
    status: str,
    note: str | None,
    actor: str,
) -> ImportException:
    normalized_status = status.strip().lower()
    if normalized_status not in {"open", "resolved", "ignored"}:
        raise ValueError("异常状态仅支持 open、resolved、ignored")

    item = db.get(ImportException, exception_id)
    if item is None:
        raise ValueError("导入异常不存在")

    item.status = normalized_status
    item.resolution_note = note
    if normalized_status == "open":
        item.resolved_by = None
        item.resolved_at = None
    else:
        item.resolved_by = actor
        item.resolved_at = datetime.utcnow()
    db.add(
        AuditLog(
            actor=actor,
            action="update_import_exception_status",
            target_type="import_exception",
            target_id=str(item.id),
            detail={"status": normalized_status, "note": note},
            message=f"更新导入异常 {item.id} 状态为 {normalized_status}",
        )
    )
    db.commit()
    db.refresh(item)
    return item


def list_task_runs(db: Session, limit: int = 100, platform_account_id: int | None = None) -> list[TaskRun]:
    stmt = select(TaskRun)
    if platform_account_id is not None:
        stmt = stmt.where(TaskRun.platform_account_id == platform_account_id)
    return list(db.scalars(stmt.order_by(desc(TaskRun.started_at)).limit(limit)))


def list_import_files(db: Session, platform_account_id: int) -> list[ImportFileRead]:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    if not account.import_dir or not account.import_dir.strip():
        return []

    import_dir = Path(account.import_dir)
    if not import_dir.exists():
        return []

    file_rows: list[ImportFileRead] = []
    for file_path in sorted(import_dir.iterdir(), key=lambda item: item.stat().st_mtime, reverse=True):
        if not file_path.is_file() or file_path.suffix.lower() not in {".csv", ".xlsx", ".xls"}:
            continue
        fingerprint = file_sha256(file_path)
        analysis = ensure_import_file_analysis(db, account, file_path, fingerprint)
        batch = db.scalar(
            select(ImportBatch).where(
                ImportBatch.platform_account_id == platform_account_id,
                ImportBatch.file_path == str(file_path),
            )
        )
        file_rows.append(
            ImportFileRead(
                file_name=file_path.name,
                file_path=str(file_path),
                size_bytes=file_path.stat().st_size,
                uploaded_at=datetime.fromtimestamp(file_path.stat().st_mtime),
                processed=batch is not None,
                fingerprint=fingerprint,
                batch_id=batch.id if batch else None,
                batch_status=batch.status if batch else None,
                processed_at=batch.processed_at if batch else None,
                exception_count=batch.exception_count if batch else 0,
                analysis_status=analysis.analysis_status if analysis else None,
                analysis_summary=analysis.summary if analysis else None,
                analysis_detail=analysis.detail_message if analysis else None,
                normalized_file_name=Path(analysis.normalized_file_path).name if analysis and analysis.normalized_file_path else None,
                transformed=analysis.transformed if analysis else False,
            )
        )
    db.commit()
    return file_rows


def save_uploaded_import_file(
    db: Session,
    platform_account_id: int,
    source_path: Path,
    original_filename: str,
) -> ImportFileRead:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    logger.info(
        "import_file.saving",
        extra={
            "platform_account_id": platform_account_id,
            "source_platform": account.source_platform,
            "original_filename": original_filename,
            "source_path": str(source_path),
        },
    )
    import_dir = Path(account.import_dir)
    import_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(original_filename).name
    destination = import_dir / safe_name
    if destination.exists():
        destination = build_timestamped_destination(import_dir, destination)

    shutil.copy2(source_path, destination)
    fingerprint = file_sha256(destination)
    analysis = ensure_import_file_analysis(db, account, destination, fingerprint)
    db.add(
        AuditLog(
            actor="system",
            action="upload_import_file",
            target_type="platform_account",
            target_id=str(platform_account_id),
            detail={"file_name": destination.name, "path": str(destination)},
            message=f"上传导入文件 {destination.name}",
        )
    )
    db.commit()
    logger.info(
        "import_file.saved",
        extra={
            "platform_account_id": platform_account_id,
            "source_platform": account.source_platform,
            "file_name": destination.name,
            "file_path": str(destination),
            "file_fingerprint": fingerprint,
            "size_bytes": destination.stat().st_size,
        },
    )
    return ImportFileRead(
        file_name=destination.name,
        file_path=str(destination),
        size_bytes=destination.stat().st_size,
        uploaded_at=datetime.fromtimestamp(destination.stat().st_mtime),
        processed=False,
        fingerprint=fingerprint,
        exception_count=0,
        analysis_status=analysis.analysis_status if analysis else None,
        analysis_summary=analysis.summary if analysis else None,
        analysis_detail=analysis.detail_message if analysis else None,
        normalized_file_name=Path(analysis.normalized_file_path).name if analysis and analysis.normalized_file_path else None,
        transformed=analysis.transformed if analysis else False,
    )


def build_timestamped_destination(import_dir: Path, destination: Path) -> Path:
    while True:
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        candidate = import_dir / f"{destination.stem}-{timestamp}{destination.suffix}"
        if not candidate.exists():
            return candidate


def get_dashboard_overview(
    db: Session,
    *,
    accessible_platform_account_ids: list[int] | None = None,
) -> DashboardOverviewResponse:
    platform_accounts = list_platform_accounts(db, accessible_platform_account_ids=accessible_platform_account_ids)
    orders = list_orders(db, limit=500, accessible_platform_account_ids=accessible_platform_account_ids)
    batches = list_batches(db, limit=500)
    exceptions = list_exceptions(db, limit=500)
    task_runs = list_task_runs(db, limit=100)

    created_total = sum(item.created_orders for item in task_runs)
    updated_total = sum(item.updated_orders for item in task_runs)
    open_exceptions = sum(1 for item in exceptions if item.status == "open")
    active_platforms = sum(1 for item in platform_accounts if item.is_active)
    latest_run = task_runs[0] if task_runs else None
    status_distribution = Counter((item.status or "unknown") for item in orders)

    metrics = [
        DashboardMetric(label="新增订单", value=created_total, note="最近任务累计新增"),
        DashboardMetric(label="订单更新", value=updated_total, note="状态与字段变更累计"),
        DashboardMetric(label="异常待处理", value=open_exceptions, note="开放异常记录", tone="alert"),
        DashboardMetric(label="在线账号", value=active_platforms, note="当前激活平台账号"),
    ]
    return DashboardOverviewResponse(
        metrics=metrics,
        active_platforms=active_platforms,
        latest_run_at=latest_run.started_at.isoformat() if latest_run else None,
        latest_run_message=latest_run.message if latest_run else None,
        open_exceptions=open_exceptions,
        order_count=len(orders),
        batch_count=len(batches),
        recent_order_statuses=dict(status_distribution),
    )


def due_accounts(db: Session) -> list[PlatformAccount]:
    now = datetime.utcnow()
    accounts = list(db.scalars(select(PlatformAccount).where(PlatformAccount.is_active.is_(True))))
    return [
        account
        for account in accounts
        if account.last_synced_at is None
        or account.last_synced_at <= now - timedelta(minutes=account.sync_interval_minutes or settings.default_sync_interval_minutes)
    ]


def run_sync_for_account(db: Session, platform_account_id: int, trigger_mode: str = "manual") -> TaskRun:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    logger.info(
        "sync.started",
        extra={
            "platform_account_id": platform_account_id,
            "source_platform": account.source_platform,
            "trigger_mode": trigger_mode,
            "import_dir": account.import_dir,
        },
    )
    task_run = TaskRun(platform_account_id=account.id, trigger_mode=trigger_mode, status="running")
    db.add(task_run)
    db.flush()

    import_dir = Path(account.import_dir)
    if not import_dir.exists():
        task_run.status = "failed"
        task_run.message = f"导入目录不存在: {import_dir}"
        task_run.finished_at = datetime.utcnow()
        db.commit()
        logger.warning(
            "sync.import_dir_missing",
            extra={
                "platform_account_id": account.id,
                "source_platform": account.source_platform,
                "import_dir": str(import_dir),
            },
        )
        return task_run

    file_paths = collect_sync_file_paths(import_dir)
    created_orders, updated_orders, exception_count = process_sync_files(db, account, task_run, file_paths)

    account.last_synced_at = datetime.utcnow()
    task_run.created_orders = created_orders
    task_run.updated_orders = updated_orders
    task_run.exception_count = exception_count
    task_run.status = "completed"
    task_run.finished_at = datetime.utcnow()
    task_run.message = f"完成同步，新增 {created_orders}，更新 {updated_orders}，异常 {exception_count}"
    db.add(
        AuditLog(
            actor="system",
            action="run_sync",
            target_type="platform_account",
            target_id=str(account.id),
            detail={
                "trigger_mode": trigger_mode,
                "created_orders": created_orders,
                "updated_orders": updated_orders,
                "exception_count": exception_count,
            },
            message=task_run.message,
        )
    )
    db.commit()
    db.refresh(task_run)
    logger.info(
        "sync.completed",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "task_run_id": task_run.id,
            "trigger_mode": trigger_mode,
            "created_orders": created_orders,
            "updated_orders": updated_orders,
            "exception_count": exception_count,
            "files_scanned": task_run.files_scanned,
            "status": task_run.status,
        },
    )
    return task_run


def run_sync_for_file(
    db: Session,
    platform_account_id: int,
    file_name: str,
    trigger_mode: str = "manual",
) -> TaskRun:
    account = db.get(PlatformAccount, platform_account_id)
    if account is None:
        raise ValueError("平台账号不存在")

    logger.info(
        "sync.single_file_started",
        extra={
            "platform_account_id": platform_account_id,
            "source_platform": account.source_platform,
            "trigger_mode": trigger_mode,
            "file_name": file_name,
            "import_dir": account.import_dir,
        },
    )
    task_run = TaskRun(platform_account_id=account.id, trigger_mode=trigger_mode, status="running")
    db.add(task_run)
    db.flush()

    import_dir = Path(account.import_dir)
    if not import_dir.exists():
        task_run.status = "failed"
        task_run.message = f"导入目录不存在: {import_dir}"
        task_run.finished_at = datetime.utcnow()
        db.commit()
        logger.warning(
            "sync.single_file_import_dir_missing",
            extra={
                "platform_account_id": account.id,
                "source_platform": account.source_platform,
                "import_dir": str(import_dir),
                "file_name": file_name,
            },
        )
        return task_run

    target_path = import_dir / Path(file_name).name
    if not target_path.exists() or not target_path.is_file():
        raise ValueError(f"文件不存在: {file_name}")

    analysis = ensure_import_file_analysis(db, account, target_path, file_sha256(target_path))
    if analysis.analysis_status != "importable":
        raise ValueError(analysis.detail_message or analysis.summary or "文件无法导入")

    created_orders, updated_orders, exception_count = process_sync_files(db, account, task_run, [target_path])

    account.last_synced_at = datetime.utcnow()
    task_run.created_orders = created_orders
    task_run.updated_orders = updated_orders
    task_run.exception_count = exception_count
    task_run.status = "completed"
    task_run.finished_at = datetime.utcnow()
    task_run.message = f"完成单文件同步，新增 {created_orders}，更新 {updated_orders}，异常 {exception_count}"
    db.add(
        AuditLog(
            actor="system",
            action="run_sync_file",
            target_type="platform_account",
            target_id=str(account.id),
            detail={
                "trigger_mode": trigger_mode,
                "file_name": target_path.name,
                "created_orders": created_orders,
                "updated_orders": updated_orders,
                "exception_count": exception_count,
            },
            message=task_run.message,
        )
    )
    db.commit()
    db.refresh(task_run)
    logger.info(
        "sync.single_file_completed",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "task_run_id": task_run.id,
            "trigger_mode": trigger_mode,
            "file_name": target_path.name,
            "created_orders": created_orders,
            "updated_orders": updated_orders,
            "exception_count": exception_count,
            "files_scanned": task_run.files_scanned,
            "status": task_run.status,
        },
    )
    return task_run


def collect_sync_file_paths(import_dir: Path) -> list[Path]:
    return sorted(
        [
            path
            for path in import_dir.iterdir()
            if path.is_file() and path.suffix.lower() in {".csv", ".xlsx", ".xls"}
        ]
    )


def process_sync_files(
    db: Session,
    account: PlatformAccount,
    task_run: TaskRun,
    file_paths: list[Path],
) -> tuple[int, int, int]:
    task_run.files_scanned = len(file_paths)
    logger.info(
        "sync.files_scanned",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "files_scanned": len(file_paths),
        },
    )

    created_orders = 0
    updated_orders = 0
    exception_count = 0

    for file_path in file_paths:
        fingerprint = file_sha256(file_path)
        analysis = ensure_import_file_analysis(db, account, file_path, fingerprint)
        if analysis.analysis_status != "importable":
            logger.info(
                "sync.file_skipped_unimportable",
                extra={
                    "platform_account_id": account.id,
                    "source_platform": account.source_platform,
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                    "analysis_status": analysis.analysis_status,
                },
            )
            continue
        existing_batch = db.scalar(
            select(ImportBatch).where(
                ImportBatch.platform_account_id == account.id,
                ImportBatch.file_path == str(file_path),
            )
        )
        if existing_batch is not None:
            logger.info(
                "sync.file_skipped_duplicate",
                extra={
                    "platform_account_id": account.id,
                    "source_platform": account.source_platform,
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                    "file_fingerprint": fingerprint,
                    "batch_id": existing_batch.id,
                },
            )
            continue

        try:
            with db.begin_nested():
                batch = ImportBatch(
                    platform_account_id=account.id,
                    file_name=file_path.name,
                    file_path=str(file_path),
                    file_fingerprint=fingerprint,
                    status="processing",
                )
                db.add(batch)
                db.flush()
        except IntegrityError:
            logger.info(
                "sync.file_skipped_concurrent_duplicate",
                extra={
                    "platform_account_id": account.id,
                    "source_platform": account.source_platform,
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                    "file_fingerprint": fingerprint,
                },
            )
            continue
        logger.info(
            "sync.file_processing_started",
            extra={
                "platform_account_id": account.id,
                "source_platform": account.source_platform,
                "batch_id": batch.id,
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_fingerprint": fingerprint,
            },
        )

        try:
            parse_source_path = resolve_import_parse_path(file_path, analysis)
            orders, parse_exceptions = parse_platform_file(account.source_platform, parse_source_path)
            orders = attach_order_import_metadata(orders, batch)
            batch.raw_count = len(orders) + len(parse_exceptions)
            batch.success_count, batch.update_count = upsert_orders(db, account, orders)
            batch.exception_count = persist_exceptions(db, batch, account, parse_exceptions)
            batch.status = "completed"
            batch.processed_at = datetime.utcnow()
            created_orders += batch.success_count
            updated_orders += batch.update_count
            exception_count += batch.exception_count
            logger.info(
                "sync.file_processing_completed",
                extra={
                    "platform_account_id": account.id,
                    "source_platform": account.source_platform,
                    "batch_id": batch.id,
                    "file_name": file_path.name,
                    "raw_count": batch.raw_count,
                    "created_orders": batch.success_count,
                    "updated_orders": batch.update_count,
                    "exception_count": batch.exception_count,
                },
            )
        except Exception as exc:  # noqa: BLE001
            batch.status = "failed"
            batch.error_message = str(exc)
            batch.processed_at = datetime.utcnow()
            exception_count += persist_exceptions(
                db,
                batch,
                account,
                [ParsedException("parse_failed", str(exc), None, {"file": str(file_path)}, "error")],
            )
            logger.exception(
                "sync.file_processing_failed",
                extra={
                    "platform_account_id": account.id,
                    "source_platform": account.source_platform,
                    "batch_id": batch.id,
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                },
            )

    return created_orders, updated_orders, exception_count


def persist_exceptions(
    db: Session,
    batch: ImportBatch,
    account: PlatformAccount,
    exceptions: list[ParsedException],
) -> int:
    if exceptions:
        logger.warning(
            "sync.persist_exceptions",
            extra={
                "platform_account_id": account.id,
                "source_platform": account.source_platform,
                "batch_id": batch.id,
                "file_name": batch.file_name,
                "exception_count": len(exceptions),
            },
        )
    for item in exceptions:
        raw_payload = {
            **(item.raw_payload or {}),
            "source_file_name": batch.file_name,
            "source_batch_id": batch.id,
            "source_platform": account.source_platform,
        }
        db.add(
            ImportException(
                batch_id=batch.id,
                platform_account_id=account.id,
                exception_type=item.exception_type,
                severity=item.severity,
                message=item.message,
                row_number=item.row_number,
                raw_payload=raw_payload,
            )
        )
    db.flush()
    return len(exceptions)


def ensure_import_file_analysis(
    db: Session,
    account: PlatformAccount,
    file_path: Path,
    fingerprint: str | None = None,
) -> ImportFileAnalysis:
    analysis = db.scalar(
        select(ImportFileAnalysis).where(
            ImportFileAnalysis.platform_account_id == account.id,
            ImportFileAnalysis.file_path == str(file_path),
        )
    )
    normalized_path_missing = bool(analysis and analysis.normalized_file_path and not Path(analysis.normalized_file_path).exists())
    if analysis is not None and analysis.file_fingerprint == (fingerprint or analysis.file_fingerprint) and not normalized_path_missing:
        return analysis

    preprocessing_dir = Path(account.import_dir) / ".stitch-preprocessed"
    result = analyze_import_file(account.source_platform, file_path, preprocessing_dir, db)
    if analysis is None:
        try:
            with db.begin_nested():
                analysis = ImportFileAnalysis(
                    platform_account_id=account.id,
                    file_name=file_path.name,
                    file_path=str(file_path),
                    file_fingerprint=fingerprint or file_sha256(file_path),
                )
                db.add(analysis)
                db.flush()
        except IntegrityError:
            analysis = db.scalar(
                select(ImportFileAnalysis).where(
                    ImportFileAnalysis.platform_account_id == account.id,
                    ImportFileAnalysis.file_path == str(file_path),
                )
            )
            if analysis is None:
                raise

    analysis.file_name = file_path.name
    analysis.file_fingerprint = fingerprint or file_sha256(file_path)
    analysis.analysis_status = result.status
    analysis.summary = result.summary
    analysis.detail_message = result.detail_message
    analysis.normalized_file_path = result.normalized_file_path
    analysis.transformed = result.transformed
    db.add(analysis)
    db.flush()
    logger.info(
        "import_file.analyzed",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "file_name": file_path.name,
            "analysis_status": analysis.analysis_status,
            "transformed": analysis.transformed,
        },
    )
    return analysis


def resolve_import_parse_path(file_path: Path, analysis: ImportFileAnalysis | None) -> Path:
    if analysis and analysis.normalized_file_path:
        normalized_path = Path(analysis.normalized_file_path)
        if normalized_path.exists():
            return normalized_path
    return file_path


def attach_order_import_metadata(orders: list[NormalizedOrder], batch: ImportBatch) -> list[NormalizedOrder]:
    for normalized in orders:
        normalized.raw_payload = {
            **(normalized.raw_payload or {}),
            "source_file_name": batch.file_name,
            "source_batch_id": batch.id,
        }
    return orders


def upsert_orders(db: Session, account: PlatformAccount, orders: list[NormalizedOrder]) -> tuple[int, int]:
    created_orders = 0
    updated_orders = 0
    for normalized in orders:
        structured = extract_structured_order_data(normalized)
        order_values = build_order_values(normalized, structured)
        existing = find_existing_order(db, account, normalized)
        if existing is None:
            try:
                with db.begin_nested():
                    created_order = Order(
                        platform_account_id=account.id,
                        **order_values,
                        raw_payload=normalized.raw_payload,
                    )
                    db.add(created_order)
                    db.flush()
                    sync_order_related_records(db, created_order, structured)
                    db.add(
                        OrderChangeLog(
                            order_id=created_order.id,
                            change_type="created",
                            changed_fields={},
                        )
                    )
                created_orders += 1
                continue
            except IntegrityError:
                existing = find_existing_order(db, account, normalized)
                if existing is None:
                    raise

        changed_fields = build_changed_fields(existing, order_values)
        structured_changes = sync_order_related_records(db, existing, structured)
        changed_fields.update(structured_changes)
        if not changed_fields:
            continue

        for field_name, value in order_values.items():
            setattr(existing, field_name, value)
        existing.raw_payload = normalized.raw_payload
        db.flush()
        db.add(
            OrderChangeLog(
                order_id=existing.id,
                change_type=derive_change_type(changed_fields),
                changed_fields=changed_fields,
            )
        )
        updated_orders += 1

    db.flush()
    logger.info(
        "sync.orders_upserted",
        extra={
            "platform_account_id": account.id,
            "source_platform": account.source_platform,
            "input_orders": len(orders),
            "created_orders": created_orders,
            "updated_orders": updated_orders,
        },
    )
    return created_orders, updated_orders


def find_existing_order(db: Session, account: PlatformAccount, normalized: NormalizedOrder) -> Order | None:
    return db.scalar(
        select(Order).where(
            Order.source_platform == normalized.source_platform,
            Order.platform_account_id == account.id,
            Order.platform_order_id == normalized.platform_order_id,
        )
    )


def build_order_values(normalized: NormalizedOrder, structured: StructuredOrderData) -> dict[str, Any]:
    return {
        "source_platform": normalized.source_platform,
        "platform_order_id": normalized.platform_order_id,
        "supplier_order_id": normalized.supplier_order_id,
        "customer_name": normalized.customer_name,
        "phone": normalized.phone,
        "email": normalized.email,
        "product_name": normalized.product_name,
        "product_code": normalized.product_code,
        "travel_date": normalized.travel_date,
        "pax": normalized.pax,
        "amount": normalized.amount,
        "currency": normalized.currency,
        "status": normalized.status,
        "booked_at": normalized.booked_at,
        "remarks": normalized.remarks,
        **structured.order_fields,
    }


def build_changed_fields(order: Order, new_values: dict[str, Any]) -> dict[str, dict[str, Any]]:
    changed_fields: dict[str, dict[str, Any]] = {}
    for field_name in TRACKED_FIELDS:
        old_value = getattr(order, field_name)
        new_value = new_values.get(field_name)
        if old_value != new_value:
            changed_fields[field_name] = {"old": serialize_value(old_value), "new": serialize_value(new_value)}
    return changed_fields


def sync_order_related_records(db: Session, order: Order, structured: StructuredOrderData) -> dict[str, dict[str, Any]]:
    changed_fields: dict[str, dict[str, Any]] = {}

    old_travelers = serialize_travelers(order.travelers)
    new_travelers = [serialize_mapping(item) for item in structured.travelers]
    if old_travelers != new_travelers:
        order.travelers.clear()
        for item in structured.travelers:
            order.travelers.append(OrderTraveler(**item))
        changed_fields["travelers"] = {"old": old_travelers, "new": new_travelers}

    old_flights = serialize_flights(order.flights)
    new_flights = [serialize_mapping(item) for item in structured.flights]
    if old_flights != new_flights:
        order.flights.clear()
        for item in structured.flights:
            order.flights.append(OrderFlight(**item))
        changed_fields["flights"] = {"old": old_flights, "new": new_flights}

    old_fulfillment = serialize_fulfillment(order.fulfillment)
    new_fulfillment = serialize_mapping(structured.fulfillment) if structured.fulfillment else None
    if old_fulfillment != new_fulfillment:
        if new_fulfillment is None:
            order.fulfillment = None
        elif order.fulfillment is None:
            order.fulfillment = OrderFulfillment(**structured.fulfillment)
        else:
            for key, value in structured.fulfillment.items():
                setattr(order.fulfillment, key, value)
        changed_fields["fulfillment"] = {"old": old_fulfillment, "new": new_fulfillment}

    db.flush()
    return changed_fields


def serialize_travelers(items: list[OrderTraveler]) -> list[dict[str, Any]]:
    return [
        serialize_mapping(
            {
                "sequence_no": item.sequence_no,
                "traveler_label": item.traveler_label,
                "full_name": item.full_name,
                "first_name": item.first_name,
                "last_name": item.last_name,
                "passport_first_name": item.passport_first_name,
                "passport_last_name": item.passport_last_name,
                "passport_name": item.passport_name,
                "nationality": item.nationality,
                "gender": item.gender,
                "passport_expiry_date": item.passport_expiry_date,
                "phone": item.phone,
                "email": item.email,
            }
        )
        for item in items
    ]


def serialize_flights(items: list[OrderFlight]) -> list[dict[str, Any]]:
    return [
        serialize_mapping(
            {
                "segment_type": item.segment_type,
                "airport_code": item.airport_code,
                "airport_name": item.airport_name,
                "flight_number": item.flight_number,
                "flight_date": item.flight_date,
                "flight_time": item.flight_time,
                "contact_channel": item.contact_channel,
                "contact_value": item.contact_value,
                "notes": item.notes,
            }
        )
        for item in items
    ]


def serialize_fulfillment(item: OrderFulfillment | None) -> dict[str, Any] | None:
    if item is None:
        return None
    return serialize_mapping(
        {
            "service_type": item.service_type,
            "service_direction": item.service_direction,
            "airport_code": item.airport_code,
            "airport_name": item.airport_name,
            "status": item.status,
            "contact_channel": item.contact_channel,
            "contact_value": item.contact_value,
            "visa_option": item.visa_option,
            "visa_valid_from": item.visa_valid_from,
            "submission_date": item.submission_date,
            "issuance_date": item.issuance_date,
            "submitted_by": item.submitted_by,
            "received_by": item.received_by,
            "pax": item.pax,
            "notes": item.notes,
        }
    )


def serialize_mapping(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: serialize_value(value) if isinstance(value, (date, datetime)) else value for key, value in payload.items()}


def derive_change_type(changed_fields: dict[str, dict[str, Any]]) -> str:
    if "status" in changed_fields:
        new_status = str(changed_fields["status"]["new"]).lower()
        if "cancel" in new_status or "取消" in new_status:
            return "cancelled"
        if "resched" in new_status or "改期" in new_status:
            return "rescheduled"
    return "updated"


def serialize_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return None if value is None else str(value)


def file_sha256(file_path: Path) -> str:
    sha = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            sha.update(chunk)
    return sha.hexdigest()
