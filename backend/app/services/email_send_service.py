from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import parsedate_to_datetime
import email as email_lib
import imaplib
import smtplib

from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Query, Session

from app.core.config import settings
from app.core.logging import get_logger
from app.models.email_account import EmailAccount
from app.models.email_outbox import EmailOutbox
from app.models.order import Order
from app.services.email_account_service import (
    get_email_account,
    get_imap_password,
    get_smtp_password,
)
from app.services.email_sync_service import _decode_header_value, _extract_body

logger = get_logger(__name__)

COMPANY_NAME = "Executive Travel"
CONTACT_INFO = "如有任何问题，请直接回复此邮件联系我们。"
SENT_FOLDER_CANDIDATES = [
    "[Gmail]/Sent Mail",
    "[Google Mail]/Sent Mail",
    "Sent Mail",
    "Sent",
    "INBOX.Sent",
    "Sent Messages",
]


def _build_travel_reminder_subject(order: Order) -> str:
    product = order.product_name or "您的行程"
    return f"【出行提醒】{product} 将于 {order.travel_date} 出行"


def _build_travel_reminder_body(order: Order) -> str:
    lines = [
        f"尊敬的 {order.customer_name or '旅客'}，您好：",
        "",
        "您的行程订单信息如下：",
        "",
        f"  订单编号：{order.platform_order_id or '-'}",
        f"  产品名称：{order.product_name or '-'}",
        f"  出行日期：{order.travel_date or '-'}",
        f"  出行人数：{order.pax or order.adult_count or '-'} 人",
    ]
    if order.service_type:
        lines.append(f"  服务类型：{order.service_type}")
    if order.flight_number:
        lines.append(f"  航班号：{order.flight_number}")
    if order.airport_name:
        lines.append(f"  机场：{order.airport_name}")
    lines.extend(["", CONTACT_INFO, "", "祝旅途顺利。", "", COMPANY_NAME])
    return "\n".join(lines)


def _build_confirmation_request_body(order: Order) -> str:
    lines = [
        f"尊敬的 {order.customer_name or '旅客'}，您好：",
        "",
        "为了确保您的行程安排无误，请确认以下信息：",
        "",
        f"  订单编号：{order.platform_order_id or '-'}",
        f"  产品名称：{order.product_name or '-'}",
        f"  出行日期：{order.travel_date or '-'}",
        f"  出行人数：{order.pax or order.adult_count or '-'} 人",
        "",
        "如需修改，请直接回复此邮件说明变更内容。",
        "",
        COMPANY_NAME,
    ]
    return "\n".join(lines)


def _extract_addresses(header_value: str | None) -> list[str]:
    if not header_value:
        return []
    return [part.strip() for part in header_value.split(",") if part.strip()]


def _normalize_sent_at(date_value: str | None) -> datetime:
    if not date_value:
        return datetime.utcnow()
    try:
        parsed = parsedate_to_datetime(date_value)
        if parsed.tzinfo is not None:
            return parsed.astimezone().replace(tzinfo=None)
        return parsed
    except Exception:
        return datetime.utcnow()


def _guess_sent_folder(imap_conn: imaplib.IMAP4_SSL) -> str:
    try:
        status, folders = imap_conn.list()
    except Exception:
        status, folders = "NO", []
    if status == "OK" and folders:
        decoded_folders: list[str] = []
        for raw_folder in folders:
            folder_text = raw_folder.decode("utf-8", errors="replace")
            if "\\Sent" in folder_text:
                return folder_text.rsplit(' "/" ', 1)[-1].strip('"')
            folder_name = folder_text.rsplit(' "/" ', 1)[-1].strip('"')
            decoded_folders.append(folder_name)
        lowered = {folder.lower(): folder for folder in decoded_folders}
        for candidate in SENT_FOLDER_CANDIDATES:
            if candidate.lower() in lowered:
                return lowered[candidate.lower()]
    return SENT_FOLDER_CANDIDATES[0]


def build_email_outbox_query(
    db: Session,
    status: str | None = None,
    email_type: str | None = None,
    order_id: int | None = None,
    email_account_id: int | None = None,
    keyword: str | None = None,
) -> Query[EmailOutbox]:
    query = db.query(EmailOutbox)
    if status:
        query = query.filter(EmailOutbox.status == status)
    if email_type:
        query = query.filter(EmailOutbox.email_type == email_type)
    if order_id is not None:
        query = query.filter(EmailOutbox.order_id == order_id)
    if email_account_id is not None:
        query = query.filter(EmailOutbox.email_account_id == email_account_id)
    if keyword:
        query = query.filter(
            (EmailOutbox.subject.ilike(f"%{keyword}%"))
            | (EmailOutbox.to_address.ilike(f"%{keyword}%"))
            | (EmailOutbox.body_text.ilike(f"%{keyword}%"))
        )
    return query


def list_email_outbox(
    db: Session,
    status: str | None = None,
    email_type: str | None = None,
    order_id: int | None = None,
    email_account_id: int | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> dict:
    query = build_email_outbox_query(
        db,
        status=status,
        email_type=email_type,
        order_id=order_id,
        email_account_id=email_account_id,
        keyword=keyword,
    )
    total = query.count()
    total_pages = max(1, (total + page_size - 1) // page_size)
    items = (
        query.order_by(
            EmailOutbox.sent_at.desc(),
            EmailOutbox.created_at.desc(),
            EmailOutbox.id.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def sync_sent_emails_for_account(db: Session, account_id: int, max_fetch: int = 100) -> int:
    """同步邮箱已发送文件夹，补齐发件箱历史。"""

    account = get_email_account(db, account_id)
    if account is None:
        raise ValueError(f"邮箱账号 {account_id} 不存在")

    password = get_imap_password(db, account)
    synced_count = 0

    with imaplib.IMAP4_SSL(account.imap_host, account.imap_port) as imap_conn:
        imap_conn.login(account.imap_username, password)
        sent_folder = _guess_sent_folder(imap_conn)
        status, _ = imap_conn.select(sent_folder, readonly=True)
        if status != "OK":
            raise ValueError(f"无法打开已发送文件夹：{sent_folder}")

        status, data = imap_conn.uid("search", None, "ALL")
        if status != "OK":
            raise ValueError("无法读取已发送邮件列表")

        uid_list = data[0].split() if data and data[0] else []
        selected_uids = uid_list[-max_fetch:]

        for uid_bytes in selected_uids:
            uid = uid_bytes.decode("utf-8")
            status, msg_data = imap_conn.uid("fetch", uid, "(RFC822)")
            if status != "OK" or not msg_data or not msg_data[0]:
                continue

            raw_email = msg_data[0][1]
            msg = email_lib.message_from_bytes(raw_email)
            external_message_id = msg.get("Message-ID") or f"sent-{account_id}-{uid}"

            existing = (
                db.query(EmailOutbox)
                .filter(
                    EmailOutbox.email_account_id == account_id,
                    EmailOutbox.external_message_id == external_message_id,
                )
                .first()
            )
            if existing:
                continue

            to_addresses = _extract_addresses(msg.get("To"))
            cc_addresses = _extract_addresses(msg.get("Cc")) or None
            body_text, body_html = _extract_body(msg)
            sent_at = _normalize_sent_at(msg.get("Date"))
            subject = _decode_header_value(msg.get("Subject"))

            item = EmailOutbox(
                email_account_id=account_id,
                external_message_id=external_message_id,
                to_address=(to_addresses[0] if to_addresses else account.email_address)[:255],
                cc_addresses=cc_addresses,
                subject=subject or "(No subject)",
                body_text=body_text or body_html or "",
                body_html=body_html,
                email_type="mailbox_sent",
                status="sent",
                scheduled_at=sent_at,
                sent_at=sent_at,
            )
            db.add(item)
            synced_count += 1

    db.commit()
    logger.info("email_outbox.synced_sent_mail", extra={"account_id": account_id, "synced_count": synced_count})
    return synced_count


def send_email(db: Session, outbox_id: int) -> bool:
    claimed = db.execute(
        update(EmailOutbox)
        .where(
            EmailOutbox.id == outbox_id,
            EmailOutbox.status.in_(("queued", "failed", "draft")),
        )
        .values(status="sending", error_message=None)
    ).rowcount
    db.commit()
    if not claimed:
        item = db.query(EmailOutbox).filter(EmailOutbox.id == outbox_id).first()
        if item is None:
            raise ValueError(f"鍙戜欢璁板綍 {outbox_id} 涓嶅瓨鍦?)
        return False

    item = db.query(EmailOutbox).filter(EmailOutbox.id == outbox_id).first()
    if item is None:
        raise ValueError(f"发件记录 {outbox_id} 不存在")
    account = get_email_account(db, item.email_account_id)
    if account is None:
        item.status = "failed"
        item.error_message = "发送邮箱账号不存在"
        db.commit()
        return False

    password = get_smtp_password(db, account)
    msg = MIMEMultipart("alternative")
    msg["From"] = f"{account.display_name} <{account.email_address}>"
    msg["To"] = item.to_address
    if item.cc_addresses:
        msg["Cc"] = ", ".join(item.cc_addresses)
    msg["Subject"] = item.subject
    msg.attach(MIMEText(item.body_text, "plain", "utf-8"))
    if item.body_html:
        msg.attach(MIMEText(item.body_html, "html", "utf-8"))

    try:
        with smtplib.SMTP(account.smtp_host, account.smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(account.smtp_username, password)
            recipients = [item.to_address]
            if item.cc_addresses:
                recipients.extend(item.cc_addresses)
            server.sendmail(account.email_address, recipients, msg.as_string())

        item.status = "sent"
        item.sent_at = datetime.utcnow()
        item.error_message = None
        db.commit()
        logger.info("email_send.sent", extra={"outbox_id": outbox_id, "to": item.to_address})
        return True
    except Exception as exc:
        item.retry_count += 1
        item.status = "failed" if item.retry_count >= settings.email_max_retry_count else "queued"
        item.error_message = str(exc)
        db.commit()
        logger.error("email_send.failed", extra={"outbox_id": outbox_id, "error": str(exc)})
        return False


def process_outbox_queue(db: Session) -> int:
    now = datetime.utcnow()
    items = db.query(EmailOutbox).filter(EmailOutbox.status == "queued").all()
    sent_count = 0
    for item in items:
        if item.scheduled_at and item.scheduled_at > now:
            continue
        try:
            if send_email(db, item.id):
                sent_count += 1
        except Exception as exc:
            logger.error("email_send.queue_item_failed", extra={"outbox_id": item.id, "error": str(exc)})
    return sent_count


def send_travel_reminders(db: Session, days_before: int = 3) -> int:
    target_date = (datetime.utcnow() + timedelta(days=days_before)).date()
    orders = db.query(Order).filter(
        Order.travel_date == target_date,
        Order.email.isnot(None),
        Order.status != "cancelled",
    ).all()
    if not orders:
        return 0

    accounts = db.query(EmailAccount).filter(EmailAccount.is_active.is_(True)).all()
    if not accounts:
        logger.warning("email_send.no_active_accounts")
        return 0

    account = accounts[0]
    generated = 0
    for order in orders:
        if not order.email:
            continue
        existing = db.query(EmailOutbox).filter(
            EmailOutbox.order_id == order.id,
            EmailOutbox.email_type == "travel_reminder",
            EmailOutbox.status.in_(["draft", "queued", "sent"]),
        ).first()
        if existing:
            continue

        try:
            with db.begin_nested():
                item = EmailOutbox(
                    email_account_id=account.id,
                    order_id=order.id,
                    to_address=order.email,
                    subject=_build_travel_reminder_subject(order),
                    body_text=_build_travel_reminder_body(order),
                    email_type="travel_reminder",
                    status="queued",
                )
                db.add(item)
                db.flush()
            generated += 1
        except IntegrityError:
            logger.info("email_send.reminder_duplicate_skipped", extra={"order_id": order.id})

    db.commit()
    logger.info("email_send.reminders_generated", extra={"generated": generated, "target_date": str(target_date)})
    return generated


def preview_reminder_email(db: Session, order_id: int, email_account_id: int) -> dict:
    order = db.query(Order).filter(Order.id == order_id).first()
    if order is None:
        raise ValueError(f"订单 {order_id} 不存在")

    return {
        "to_address": order.email or "",
        "subject": _build_travel_reminder_subject(order),
        "body_text": _build_travel_reminder_body(order),
    }
