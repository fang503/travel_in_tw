import tempfile
from datetime import date, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, Request, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.dependencies import ensure_platform_account_access, extract_bearer_token, get_current_user, require_permission
from app.core.access_control import (
    PERMISSION_AI_PREPROCESS_MANAGE,
    PERMISSION_DASHBOARD_VIEW,
    PERMISSION_IMPORTS_MANAGE,
    PERMISSION_ORDERS_EXPORT,
    PERMISSION_ORDERS_VIEW,
    PERMISSION_PLATFORM_ACCOUNTS_MANAGE,
    PERMISSION_PLATFORM_ACCOUNTS_READ,
    PERMISSION_STATS_VIEW,
    PERMISSION_USERS_MANAGE,
)
from app.core.logging import get_logger
from app.db.session import get_db
from app.models import User
from app.schemas.ai_preprocess_setting import (
    AiModelOptionCreate,
    AiModelOptionRead,
    AiModelOptionUpdate,
    AiPreprocessSettingRead,
    AiPreprocessSettingUpdate,
)
from app.schemas.ai_usage import AiUsageRecordRead, AiUsageSummaryResponse
from app.schemas.auth import (
    AuthUserRead,
    ChangePasswordRequest,
    ChangePasswordResponse,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    RevokeSessionResponse,
    UserSessionRead,
)
from app.schemas.dashboard import DashboardOverviewResponse
from app.schemas.import_batch import ImportBatchRead
from app.schemas.import_exception import ImportExceptionRead, ImportExceptionStatusUpdate
from app.schemas.import_file import ImportFileRead
from app.schemas.order import OrderRead
from app.schemas.order_stats import OrderStatsOverviewResponse
from app.schemas.order_timeline import OrderTimelineResponse
from app.schemas.platform_account import PlatformAccountCreate, PlatformAccountRead, PlatformAccountUpdate
from app.schemas.task_run import SyncFileRunRequest, SyncJobRunRequest, SyncJobRunResponse, TaskRunRead
from app.schemas.user_management import UserManageCreate, UserManageRead, UserManageUpdate
from app.services.ai_preprocess_settings_service import (
    create_ai_model_option,
    delete_ai_model_option,
    get_or_create_ai_preprocess_setting,
    list_ai_model_options,
    serialize_ai_preprocess_setting,
    update_ai_model_option,
    update_ai_preprocess_setting,
)
from app.services.ai_usage_service import get_ai_usage_summary, list_ai_usage_records, parse_usage_datetime
from app.services.auth_service import (
    authenticate_user,
    change_password,
    create_session,
    list_active_sessions,
    revoke_session,
    revoke_session_by_id,
)
from app.services.order_export_service import build_fulfillment_workbook, build_orders_csv, build_orders_xlsx
from app.services.order_timeline_service import get_order_timeline
from app.services.stats_service import get_order_stats_overview
from app.services.sync_service import (
    bootstrap_defaults,
    create_platform_account,
    delete_platform_account,
    get_dashboard_overview,
    list_batches,
    list_exceptions,
    list_import_files,
    list_orders,
    list_platform_accounts,
    list_task_runs,
    run_sync_for_account,
    run_sync_for_file,
    save_uploaded_import_file,
    update_import_exception_status,
    update_platform_account,
)
from app.services.user_service import (
    build_auth_user_read,
    create_user,
    list_accessible_platform_account_ids,
    list_users,
    update_user,
)

router = APIRouter()
logger = get_logger(__name__)
protected_router = APIRouter()


@router.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> LoginResponse:
    bootstrap_defaults(db)
    user = authenticate_user(db, payload.username, payload.password)
    if user is None:
        logger.warning(
            "login.failed",
            extra={"username": payload.username, "path": request.url.path},
        )
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token, expires_at = create_session(
        db,
        user,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    logger.info("login.succeeded", extra={"username": payload.username})
    auth_user = build_auth_user_read(db, user)
    return LoginResponse(
        **auth_user.model_dump(),
        token=token,
        expires_at=expires_at.isoformat(),
    )


@router.get("/auth/me", response_model=AuthUserRead)
def get_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AuthUserRead:
    return build_auth_user_read(db, current_user)


@router.post("/auth/logout", response_model=LogoutResponse)
def logout(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> LogoutResponse:
    token = extract_bearer_token(authorization)
    if token:
        revoke_session(db, token)
    return LogoutResponse(message=f"{current_user.username} logged out")


@router.get("/auth/sessions", response_model=list[UserSessionRead])
def get_auth_sessions(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[UserSessionRead]:
    token = extract_bearer_token(authorization)
    return [UserSessionRead(**item) for item in list_active_sessions(db, current_user, token)]


@router.delete("/auth/sessions/{session_id}", response_model=RevokeSessionResponse)
def delete_auth_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RevokeSessionResponse:
    if not revoke_session_by_id(db, current_user, session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    return RevokeSessionResponse(message="Session revoked")


@router.post("/auth/change-password", response_model=ChangePasswordResponse)
def post_change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChangePasswordResponse:
    try:
        change_password(db, current_user, payload.old_password, payload.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ChangePasswordResponse(message="Password updated, please login again")


@protected_router.get("/dashboard", response_model=DashboardOverviewResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_DASHBOARD_VIEW)),
) -> DashboardOverviewResponse:
    return get_dashboard_overview(
        db,
        accessible_platform_account_ids=list_accessible_platform_account_ids(db, current_user),
    )


@protected_router.get("/platform-accounts", response_model=list[PlatformAccountRead])
def get_platform_accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_PLATFORM_ACCOUNTS_READ)),
) -> list[PlatformAccountRead]:
    return list_platform_accounts(
        db,
        accessible_platform_account_ids=list_accessible_platform_account_ids(db, current_user),
    )


@protected_router.get("/ai-preprocess-settings", response_model=AiPreprocessSettingRead)
def get_ai_preprocess_settings(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> AiPreprocessSettingRead:
    setting = get_or_create_ai_preprocess_setting(db)
    return serialize_ai_preprocess_setting(setting, db)


@protected_router.put("/ai-preprocess-settings", response_model=AiPreprocessSettingRead)
def put_ai_preprocess_settings(
    payload: AiPreprocessSettingUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> AiPreprocessSettingRead:
    try:
        setting = update_ai_preprocess_setting(db, payload.model_dump())
        return serialize_ai_preprocess_setting(setting, db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@protected_router.get("/ai-model-options", response_model=list[AiModelOptionRead])
def get_ai_model_options(
    include_disabled: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> list[AiModelOptionRead]:
    return list_ai_model_options(db, include_disabled=include_disabled)


@protected_router.post("/ai-model-options", response_model=AiModelOptionRead)
def post_ai_model_option(
    payload: AiModelOptionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> AiModelOptionRead:
    try:
        return create_ai_model_option(db, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@protected_router.put("/ai-model-options/{option_id}", response_model=AiModelOptionRead)
def put_ai_model_option(
    option_id: int,
    payload: AiModelOptionUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> AiModelOptionRead:
    try:
        return update_ai_model_option(db, option_id, payload.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@protected_router.delete("/ai-model-options/{option_id}")
def delete_ai_model_option_route(
    option_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> dict[str, bool]:
    try:
        delete_ai_model_option(db, option_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"ok": True}


@protected_router.get("/ai-usage/summary", response_model=AiUsageSummaryResponse)
def get_ai_usage_summary_route(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    feature: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> AiUsageSummaryResponse:
    resolved_start_at = start_at or parse_usage_datetime(start_date)
    resolved_end_at = end_at or parse_usage_datetime(end_date, end_of_day=True)
    return get_ai_usage_summary(
        db,
        start_at=resolved_start_at,
        end_at=resolved_end_at,
        feature=feature,
        provider=provider,
        model=model,
    )


@protected_router.get("/ai-usage/records", response_model=list[AiUsageRecordRead])
def get_ai_usage_records_route(
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    feature: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_AI_PREPROCESS_MANAGE)),
) -> list[AiUsageRecordRead]:
    resolved_start_at = start_at or parse_usage_datetime(start_date)
    resolved_end_at = end_at or parse_usage_datetime(end_date, end_of_day=True)
    return list_ai_usage_records(
        db,
        start_at=resolved_start_at,
        end_at=resolved_end_at,
        feature=feature,
        provider=provider,
        model=model,
        limit=limit,
    )


@protected_router.post("/platform-accounts", response_model=PlatformAccountRead)
def post_platform_account(
    payload: PlatformAccountCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_PLATFORM_ACCOUNTS_MANAGE)),
) -> PlatformAccountRead:
    return create_platform_account(db, payload.model_dump())


@protected_router.put("/platform-accounts/{platform_account_id}", response_model=PlatformAccountRead)
def put_platform_account(
    platform_account_id: int,
    payload: PlatformAccountUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_PLATFORM_ACCOUNTS_MANAGE)),
) -> PlatformAccountRead:
    try:
        return update_platform_account(db, platform_account_id, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@protected_router.delete("/platform-accounts/{platform_account_id}")
def delete_platform_account_route(
    platform_account_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_PLATFORM_ACCOUNTS_MANAGE)),
) -> dict[str, str]:
    try:
        delete_platform_account(db, platform_account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"message": "Platform account deleted"}


@protected_router.get("/orders", response_model=list[OrderRead])
def get_orders(
    limit: int = Query(default=500, ge=1, le=2000),
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    status: str | None = None,
    change_type: str | None = None,
    fulfillment_status: str | None = None,
    keyword: str | None = None,
    booked_date_from: date | None = None,
    booked_date_to: date | None = None,
    travel_date_from: date | None = None,
    travel_date_to: date | None = None,
    fulfillment_service_type: str | None = None,
    fulfillment_only: bool = False,
    fulfillment_date_from: date | None = None,
    fulfillment_date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_ORDERS_VIEW)),
) -> list[OrderRead]:
    accessible_platform_account_ids = list_accessible_platform_account_ids(db, current_user)
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    return list_orders(
        db,
        limit=limit,
        accessible_platform_account_ids=accessible_platform_account_ids,
        platform_account_id=platform_account_id,
        source_platform=source_platform,
        status=status,
        change_type=change_type,
        fulfillment_status=fulfillment_status,
        keyword=keyword,
        booked_date_from=booked_date_from,
        booked_date_to=booked_date_to,
        travel_date_from=travel_date_from,
        travel_date_to=travel_date_to,
        fulfillment_service_type=fulfillment_service_type,
        fulfillment_only=fulfillment_only,
        fulfillment_date_from=fulfillment_date_from,
        fulfillment_date_to=fulfillment_date_to,
    )


@protected_router.get("/orders/export")
def export_orders(
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    status: str | None = None,
    change_type: str | None = None,
    fulfillment_status: str | None = None,
    keyword: str | None = None,
    booked_date_from: date | None = None,
    booked_date_to: date | None = None,
    travel_date_from: date | None = None,
    travel_date_to: date | None = None,
    fulfillment_service_type: str | None = None,
    fulfillment_only: bool = False,
    fulfillment_date_from: date | None = None,
    fulfillment_date_to: date | None = None,
    export_format: str = "csv",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_ORDERS_EXPORT)),
) -> Response:
    accessible_platform_account_ids = list_accessible_platform_account_ids(db, current_user)
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    orders = list_orders(
        db,
        limit=10000,
        accessible_platform_account_ids=accessible_platform_account_ids,
        platform_account_id=platform_account_id,
        source_platform=source_platform,
        status=status,
        change_type=change_type,
        fulfillment_status=fulfillment_status,
        keyword=keyword,
        booked_date_from=booked_date_from,
        booked_date_to=booked_date_to,
        travel_date_from=travel_date_from,
        travel_date_to=travel_date_to,
        fulfillment_service_type=fulfillment_service_type,
        fulfillment_only=fulfillment_only,
        fulfillment_date_from=fulfillment_date_from,
        fulfillment_date_to=fulfillment_date_to,
    )
    normalized_export_format = export_format.strip().lower()
    if normalized_export_format == "xlsx":
        xlsx_content = build_orders_xlsx(orders)
        return Response(
            content=xlsx_content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": 'attachment; filename="orders-export.xlsx"'},
        )
    csv_content = build_orders_csv(orders)
    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="orders-export.csv"'},
    )


@protected_router.get("/orders/fulfillment-export")
def export_fulfillment_orders(
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    fulfillment_status: str | None = None,
    keyword: str | None = None,
    fulfillment_date_from: date | None = None,
    fulfillment_date_to: date | None = None,
    scope: str = "all",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_ORDERS_EXPORT)),
) -> Response:
    accessible_platform_account_ids = list_accessible_platform_account_ids(db, current_user)
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)

    common_filters = {
        "limit": 10000,
        "accessible_platform_account_ids": accessible_platform_account_ids,
        "platform_account_id": platform_account_id,
        "source_platform": source_platform,
        "fulfillment_status": fulfillment_status,
        "keyword": keyword,
        "fulfillment_date_from": fulfillment_date_from,
        "fulfillment_date_to": fulfillment_date_to,
    }
    normalized_scope = scope.strip().lower().replace("-", "_")
    if normalized_scope == "fast_track":
        xlsx_content = build_fulfillment_workbook(
            fast_track_orders=list_orders(db, fulfillment_service_type="fast_track", **common_filters),
        )
        filename = "fulfillment-fast-track.xlsx"
    elif normalized_scope == "visa":
        xlsx_content = build_fulfillment_workbook(
            visa_orders=list_orders(db, fulfillment_service_type="visa", **common_filters),
        )
        filename = "fulfillment-visa.xlsx"
    else:
        xlsx_content = build_fulfillment_workbook(
            fast_track_orders=list_orders(db, fulfillment_service_type="fast_track", **common_filters),
            visa_orders=list_orders(db, fulfillment_service_type="visa", **common_filters),
        )
        filename = "fulfillment-orders.xlsx"

    return Response(
        content=xlsx_content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@protected_router.get("/orders/{order_id}/timeline", response_model=OrderTimelineResponse)
def get_order_timeline_route(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_ORDERS_VIEW)),
) -> OrderTimelineResponse:
    from app.models import Order

    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    ensure_platform_account_access(db, current_user, order.platform_account_id)
    return get_order_timeline(db, order)


@protected_router.get("/order-stats/overview", response_model=OrderStatsOverviewResponse)
def get_order_stats(
    days: int = Query(default=30, ge=7, le=90),
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    change_source_platform: str | None = None,
    change_type: str | None = None,
    booked_date_from: date | None = None,
    booked_date_to: date | None = None,
    travel_date_from: date | None = None,
    travel_date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_STATS_VIEW)),
) -> OrderStatsOverviewResponse:
    accessible_platform_account_ids = list_accessible_platform_account_ids(db, current_user)
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    return get_order_stats_overview(
        db,
        days=days,
        accessible_platform_account_ids=accessible_platform_account_ids,
        platform_account_id=platform_account_id,
        source_platform=source_platform,
        change_source_platform=change_source_platform,
        change_type=change_type,
        booked_date_from=booked_date_from,
        booked_date_to=booked_date_to,
        travel_date_from=travel_date_from,
        travel_date_to=travel_date_to,
    )


@protected_router.get("/import-batches", response_model=list[ImportBatchRead])
def get_import_batches(
    platform_account_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> list[ImportBatchRead]:
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    return list_batches(db, platform_account_id=platform_account_id)


@protected_router.get("/import-exceptions", response_model=list[ImportExceptionRead])
def get_import_exceptions(
    platform_account_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> list[ImportExceptionRead]:
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    return list_exceptions(db, platform_account_id=platform_account_id)


@protected_router.patch("/import-exceptions/{exception_id}", response_model=ImportExceptionRead)
def patch_import_exception(
    exception_id: int,
    payload: ImportExceptionStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> ImportExceptionRead:
    try:
        return update_import_exception_status(
            db,
            exception_id,
            status=payload.status,
            note=payload.note,
            actor=current_user.username,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@protected_router.get("/platform-accounts/{platform_account_id}/import-files", response_model=list[ImportFileRead])
def get_import_files(
    platform_account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> list[ImportFileRead]:
    ensure_platform_account_access(db, current_user, platform_account_id)
    try:
        return list_import_files(db, platform_account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@protected_router.post("/platform-accounts/{platform_account_id}/upload-order-file", response_model=ImportFileRead)
async def post_upload_order_file(
    platform_account_id: int,
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> ImportFileRead:
    ensure_platform_account_access(db, current_user, platform_account_id)
    logger.info(
        "upload.received",
        extra={
            "platform_account_id": platform_account_id,
            "file_name": file.filename,
            "content_type": file.content_type,
            "path": request.url.path,
        },
    )
    suffix = Path(file.filename or "upload.xlsx").suffix or ".xlsx"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as handle:
        temp_path = Path(handle.name)
        content = await file.read()
        handle.write(content)
    try:
        result = save_uploaded_import_file(db, platform_account_id, temp_path, file.filename or temp_path.name)
        logger.info(
            "upload.completed",
            extra={
                "platform_account_id": platform_account_id,
                "file_name": result.file_name,
                "size_bytes": result.size_bytes,
                "temp_path": str(temp_path),
            },
        )
        return result
    except ValueError as exc:
        logger.warning(
            "upload.failed.invalid_account",
            extra={
                "platform_account_id": platform_account_id,
                "file_name": file.filename,
                "temp_path": str(temp_path),
                "detail": str(exc),
            },
        )
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        logger.exception(
            "upload.failed",
            extra={
                "platform_account_id": platform_account_id,
                "file_name": file.filename,
                "temp_path": str(temp_path),
            },
        )
        raise
    finally:
        temp_path.unlink(missing_ok=True)


@protected_router.get("/task-runs", response_model=list[TaskRunRead])
def get_task_runs(
    platform_account_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> list[TaskRunRead]:
    if platform_account_id is not None:
        ensure_platform_account_access(db, current_user, platform_account_id)
    return list_task_runs(db, platform_account_id=platform_account_id)


@protected_router.post("/sync-jobs/run", response_model=SyncJobRunResponse)
def post_sync_job(
    payload: SyncJobRunRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> SyncJobRunResponse:
    ensure_platform_account_access(db, current_user, payload.platform_account_id)
    logger.info(
        "sync.requested",
        extra={
            "platform_account_id": payload.platform_account_id,
            "trigger_mode": payload.trigger_mode,
            "path": request.url.path,
        },
    )
    try:
        task_run = run_sync_for_account(db, payload.platform_account_id, payload.trigger_mode)
    except ValueError as exc:
        logger.warning(
            "sync.request_failed.invalid_account",
            extra={
                "platform_account_id": payload.platform_account_id,
                "trigger_mode": payload.trigger_mode,
                "detail": str(exc),
            },
        )
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    logger.info(
        "sync.completed",
        extra={
            "platform_account_id": payload.platform_account_id,
            "task_run_id": task_run.id,
            "created_orders": task_run.created_orders,
            "updated_orders": task_run.updated_orders,
            "exception_count": task_run.exception_count,
            "status": task_run.status,
        },
    )
    return SyncJobRunResponse(
        task_run_id=task_run.id,
        files_scanned=task_run.files_scanned,
        created_orders=task_run.created_orders,
        updated_orders=task_run.updated_orders,
        exception_count=task_run.exception_count,
        status=task_run.status,
        message=task_run.message,
    )


@protected_router.post("/sync-jobs/run-file", response_model=SyncJobRunResponse)
def post_sync_file_job(
    payload: SyncFileRunRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_IMPORTS_MANAGE)),
) -> SyncJobRunResponse:
    ensure_platform_account_access(db, current_user, payload.platform_account_id)
    logger.info(
        "sync.file_requested",
        extra={
            "platform_account_id": payload.platform_account_id,
            "file_name": payload.file_name,
            "trigger_mode": payload.trigger_mode,
            "path": request.url.path,
        },
    )
    try:
        task_run = run_sync_for_file(
            db,
            payload.platform_account_id,
            payload.file_name,
            payload.trigger_mode,
            file_path=payload.file_path,
        )
    except ValueError as exc:
        logger.warning(
            "sync.file_request_failed",
            extra={
                "platform_account_id": payload.platform_account_id,
                "file_name": payload.file_name,
                "trigger_mode": payload.trigger_mode,
                "detail": str(exc),
            },
        )
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    logger.info(
        "sync.file_completed",
        extra={
            "platform_account_id": payload.platform_account_id,
            "file_name": payload.file_name,
            "task_run_id": task_run.id,
            "created_orders": task_run.created_orders,
            "updated_orders": task_run.updated_orders,
            "exception_count": task_run.exception_count,
            "status": task_run.status,
        },
    )
    return SyncJobRunResponse(
        task_run_id=task_run.id,
        files_scanned=task_run.files_scanned,
        created_orders=task_run.created_orders,
        updated_orders=task_run.updated_orders,
        exception_count=task_run.exception_count,
        status=task_run.status,
        message=task_run.message,
    )


@protected_router.get("/users", response_model=list[UserManageRead])
def get_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_USERS_MANAGE)),
) -> list[UserManageRead]:
    return list_users(db)


@protected_router.post("/users", response_model=UserManageRead)
def post_user(
    payload: UserManageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_USERS_MANAGE)),
) -> UserManageRead:
    try:
        return create_user(
            db,
            username=payload.username,
            full_name=payload.full_name,
            role=payload.role,
            password=payload.password,
            is_active=payload.is_active,
            assigned_platform_account_ids=payload.assigned_platform_account_ids,
            actor=current_user.username,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@protected_router.put("/users/{user_id}", response_model=UserManageRead)
def put_user(
    user_id: int,
    payload: UserManageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_USERS_MANAGE)),
) -> UserManageRead:
    try:
        return update_user(
            db,
            user_id=user_id,
            full_name=payload.full_name,
            role=payload.role,
            password=payload.password,
            is_active=payload.is_active,
            assigned_platform_account_ids=payload.assigned_platform_account_ids,
            actor=current_user.username,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


router.include_router(protected_router)

from app.api.email_routes import router as email_router

router.include_router(email_router)
