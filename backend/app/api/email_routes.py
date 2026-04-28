from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.access_control import PERMISSION_EMAIL_MANAGE
from app.core.logging import get_logger
from app.db.session import get_db
from app.models.email_event import EmailEvent
from app.models.email_message import EmailMessage
from app.models.email_outbox import EmailOutbox
from app.models.user import User
from app.schemas.email_account import (
    EmailAccountCreate,
    EmailAccountRead,
    EmailAccountUpdate,
    EmailConnectionTestRequest,
    EmailConnectionTestResult,
)
from app.schemas.email_event import (
    EmailEventMatchOrderRequest,
    EmailEventPageRead,
    EmailEventRead,
    EmailEventReviewRequest,
)
from app.schemas.email_message import EmailMessagePageRead, EmailMessageListRead, EmailMessageRead
from app.schemas.email_outbox import (
    EmailOutboxCreate,
    EmailOutboxPageRead,
    EmailOutboxRead,
    EmailOutboxUpdate,
    GenerateRemindersRequest,
    PreviewReminderRequest,
    PreviewReminderResponse,
)
from app.services.email_account_service import (
    create_email_account,
    delete_email_account,
    get_email_account,
    get_imap_password,
    get_smtp_password,
    list_email_accounts,
    test_email_connection,
    update_email_account,
)
from app.services.email_event_service import (
    list_email_events,
    list_pending_review_events,
    manual_match_order,
    match_event_to_order,
    process_pending_email_events,
    review_event,
)
from app.services.email_send_service import (
    list_email_outbox,
    preview_reminder_email,
    send_email,
    send_travel_reminders,
    sync_sent_emails_for_account,
)
from app.services.email_parser_service import parse_pending_messages
from app.services.email_sync_service import sync_emails_for_account

router = APIRouter()
logger = get_logger(__name__)


def _raise_if_connection_failed(result: dict) -> None:
    if result["imap_ok"] and result["smtp_ok"]:
        return
    raise HTTPException(
        status_code=400,
        detail=(
            "邮箱连接测试失败："
            f"IMAP {result['imap_error'] or 'OK'}；"
            f"SMTP {result['smtp_error'] or 'OK'}"
        ),
    )


@router.get("/email-accounts", response_model=list[EmailAccountRead])
def get_email_accounts(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> list[EmailAccountRead]:
    return list_email_accounts(db)


@router.post("/email-accounts/test-connection", response_model=EmailConnectionTestResult)
def post_test_connection_payload(
    payload: EmailConnectionTestRequest,
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailConnectionTestResult:
    result = test_email_connection(
        imap_host=payload.imap_host,
        imap_port=payload.imap_port,
        imap_username=payload.imap_username,
        imap_password=payload.imap_password,
        smtp_host=payload.smtp_host,
        smtp_port=payload.smtp_port,
        smtp_username=payload.smtp_username,
        smtp_password=payload.smtp_password,
    )
    return EmailConnectionTestResult(**result)


@router.post("/email-accounts", response_model=EmailAccountRead)
def post_email_account(
    payload: EmailAccountCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailAccountRead:
    conn_result = test_email_connection(
        imap_host=payload.imap_host,
        imap_port=payload.imap_port,
        imap_username=payload.imap_username,
        imap_password=payload.imap_password,
        smtp_host=payload.smtp_host,
        smtp_port=payload.smtp_port,
        smtp_username=payload.smtp_username,
        smtp_password=payload.smtp_password,
    )
    _raise_if_connection_failed(conn_result)
    try:
        return create_email_account(db, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.put("/email-accounts/{account_id}", response_model=EmailAccountRead)
def put_email_account(
    account_id: int,
    payload: EmailAccountUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailAccountRead:
    try:
        return update_email_account(db, account_id, payload.model_dump(exclude_none=True))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/email-accounts/{account_id}")
def delete_email_account_route(
    account_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> dict[str, str]:
    try:
        delete_email_account(db, account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"message": "邮箱账号已删除"}


@router.post("/email-accounts/{account_id}/test-connection", response_model=EmailConnectionTestResult)
def post_test_connection(
    account_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailConnectionTestResult:
    account = get_email_account(db, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="邮箱账号不存在")

    try:
        result = test_email_connection(
            imap_host=account.imap_host,
            imap_port=account.imap_port,
            imap_username=account.imap_username,
            imap_password=get_imap_password(db, account),
            smtp_host=account.smtp_host,
            smtp_port=account.smtp_port,
            smtp_username=account.smtp_username,
            smtp_password=get_smtp_password(db, account),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return EmailConnectionTestResult(**result)


@router.post("/email-accounts/{account_id}/sync")
def post_sync_email_account(
    account_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> dict:
    account = get_email_account(db, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="邮箱账号不存在")

    try:
        synced_count = sync_emails_for_account(db, account_id)
        parsed_count = parse_pending_messages(db)
        matched_count = process_pending_email_events(db)
        return {
            "message": "收件箱同步完成",
            "synced_count": synced_count,
            "parsed_count": parsed_count,
            "matched_count": matched_count,
        }
    except Exception as exc:
        logger.exception("email_sync.manual_failed", extra={"account_id": account_id})
        raise HTTPException(status_code=500, detail=f"邮件同步失败：{exc}") from exc


@router.post("/email-accounts/{account_id}/sync-sent")
def post_sync_sent_email_account(
    account_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> dict:
    account = get_email_account(db, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="邮箱账号不存在")

    try:
        synced_count = sync_sent_emails_for_account(db, account_id)
        return {
            "message": "发件箱同步完成",
            "synced_count": synced_count,
        }
    except Exception as exc:
        logger.exception("email_outbox.sync_sent_failed", extra={"account_id": account_id})
        raise HTTPException(status_code=500, detail=f"发件箱同步失败：{exc}") from exc


@router.get("/email-messages", response_model=EmailMessagePageRead)
def get_email_messages(
    email_account_id: int | None = None,
    source_platform: str | None = None,
    processing_status: str | None = None,
    keyword: str | None = None,
    received_from: date | None = None,
    received_to: date | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailMessagePageRead:
    query = db.query(EmailMessage)
    if email_account_id is not None:
        query = query.filter(EmailMessage.email_account_id == email_account_id)
    if source_platform:
        query = query.filter(EmailMessage.source_platform == source_platform)
    if processing_status:
        query = query.filter(EmailMessage.processing_status == processing_status)
    if keyword:
        query = query.filter(
            (EmailMessage.subject.ilike(f"%{keyword}%"))
            | (EmailMessage.from_address.ilike(f"%{keyword}%"))
            | (EmailMessage.body_text.ilike(f"%{keyword}%"))
        )
    if received_from:
        query = query.filter(EmailMessage.received_at >= received_from)
    if received_to:
        query = query.filter(EmailMessage.received_at <= received_to)

    total = query.count()
    total_pages = max(1, (total + page_size - 1) // page_size)
    items = (
        query.order_by(EmailMessage.received_at.desc(), EmailMessage.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return EmailMessagePageRead(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/email-messages/{message_id}", response_model=EmailMessageRead)
def get_email_message_detail(
    message_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailMessageRead:
    msg = db.query(EmailMessage).filter(EmailMessage.id == message_id).first()
    if msg is None:
        raise HTTPException(status_code=404, detail="邮件消息不存在")
    return msg


@router.get("/email-events", response_model=EmailEventPageRead)
def get_email_events(
    order_id: int | None = None,
    event_type: str | None = None,
    status: str | None = None,
    platform: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailEventPageRead:
    return list_email_events(
        db,
        order_id=order_id,
        event_type=event_type,
        status=status,
        platform=platform,
        page=page,
        page_size=page_size,
    )


@router.get("/email-events/pending-review", response_model=list[EmailEventRead])
def get_pending_review_events(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> list[EmailEventRead]:
    return list_pending_review_events(db)


@router.post("/email-events/{event_id}/review", response_model=EmailEventRead)
def post_review_event(
    event_id: int,
    payload: EmailEventReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailEventRead:
    try:
        result = review_event(db, event_id, payload.action, payload.note, current_user.username)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="邮件事件不存在")
    return result


@router.post("/email-events/{event_id}/match-order", response_model=EmailEventRead)
def post_match_order(
    event_id: int,
    payload: EmailEventMatchOrderRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailEventRead:
    try:
        result = manual_match_order(db, event_id, payload.order_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="邮件事件不存在")
    return result


@router.get("/email-outbox", response_model=EmailOutboxPageRead)
def get_email_outbox(
    status: str | None = None,
    email_type: str | None = None,
    order_id: int | None = None,
    email_account_id: int | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailOutboxPageRead:
    data = list_email_outbox(
        db,
        status=status,
        email_type=email_type,
        order_id=order_id,
        email_account_id=email_account_id,
        keyword=keyword,
        page=page,
        page_size=page_size,
    )
    return EmailOutboxPageRead(**data)


@router.post("/email-outbox", response_model=EmailOutboxRead)
def post_email_outbox(
    payload: EmailOutboxCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailOutboxRead:
    account = get_email_account(db, payload.email_account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="发送邮箱账号不存在")
    item = EmailOutbox(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/email-outbox/{outbox_id}", response_model=EmailOutboxRead)
def put_email_outbox(
    outbox_id: int,
    payload: EmailOutboxUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailOutboxRead:
    item = db.query(EmailOutbox).filter(EmailOutbox.id == outbox_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="发件记录不存在")
    if item.status not in ("draft", "failed"):
        raise HTTPException(status_code=400, detail="仅草稿或失败邮件允许编辑")
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/email-outbox/{outbox_id}")
def delete_email_outbox(
    outbox_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> dict[str, str]:
    item = db.query(EmailOutbox).filter(EmailOutbox.id == outbox_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="发件记录不存在")
    if item.status not in ("draft", "queued", "failed", "sent"):
        raise HTTPException(status_code=400, detail="当前邮件状态不允许删除")
    db.delete(item)
    db.commit()
    return {"message": "发件记录已删除"}


@router.post("/email-outbox/{outbox_id}/send", response_model=EmailOutboxRead)
def post_send_email(
    outbox_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> EmailOutboxRead:
    item = db.query(EmailOutbox).filter(EmailOutbox.id == outbox_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="发件记录不存在")
    if item.status == "sent":
        raise HTTPException(status_code=400, detail="该邮件已发送")

    send_email(db, outbox_id)
    db.refresh(item)
    return item


@router.post("/email-outbox/generate-reminders")
def post_generate_reminders(
    payload: GenerateRemindersRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> dict:
    try:
        count = send_travel_reminders(db, days_before=payload.days_before)
        return {"message": f"已生成 {count} 封出行提醒邮件", "generated_count": count}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"生成提醒邮件失败：{exc}") from exc


@router.post("/email-outbox/preview-reminder", response_model=PreviewReminderResponse)
def post_preview_reminder(
    payload: PreviewReminderRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PERMISSION_EMAIL_MANAGE)),
) -> PreviewReminderResponse:
    try:
        result = preview_reminder_email(db, payload.order_id, payload.email_account_id)
        return PreviewReminderResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
