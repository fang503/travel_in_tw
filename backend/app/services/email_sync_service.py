import email as email_lib
from datetime import datetime
from email.header import decode_header
from email.utils import parseaddr

import imaplib
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.email_account import EmailAccount
from app.models.email_message import EmailMessage
from app.services.email_account_service import (
    due_email_accounts,
    get_email_account,
    get_imap_password,
)

logger = get_logger(__name__)

GMAIL_IMAP_HOST = "imap.gmail.com"
GMAIL_IMAP_PORT = 993


def _decode_header_value(value: str | None) -> str:
    if not value:
        return ""
    decoded_parts = decode_header(value)
    result_parts = []
    for part, charset in decoded_parts:
        if isinstance(part, bytes):
            result_parts.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            result_parts.append(part)
    return "".join(result_parts)


def _extract_body(msg: email_lib.message.Message) -> tuple[str | None, str | None]:
    body_text = None
    body_html = None
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            if "attachment" in content_disposition:
                continue
            if content_type == "text/plain" and body_text is None:
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    body_text = payload.decode(charset, errors="replace")
            elif content_type == "text/html" and body_html is None:
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    body_html = payload.decode(charset, errors="replace")
    else:
        content_type = msg.get_content_type()
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            text = payload.decode(charset, errors="replace")
            if content_type == "text/plain":
                body_text = text
            elif content_type == "text/html":
                body_html = text
    return body_text, body_html


def _identify_platform(from_address: str) -> str | None:
    addr = from_address.lower()
    if "kkday.com" in addr or "mail.kkday.com" in addr:
        return "kkday"
    if "klook.com" in addr or "mail.klook.com" in addr:
        return "klook"
    if "rezio.io" in addr or "rezio.com" in addr or "myrezio.com" in addr:
        return "rezio"
    return None


def sync_emails_for_account(db: Session, account_id: int) -> int:
    account = get_email_account(db, account_id)
    if account is None:
        raise ValueError(f"邮箱账号 {account_id} 不存在")
    password = get_imap_password(db, account)
    synced_count = 0
    try:
        with imaplib.IMAP4_SSL(account.imap_host, account.imap_port) as imap_conn:
            imap_conn.login(account.imap_username, password)
            imap_conn.select(account.sync_folder, readonly=True)
            search_criteria = "ALL"
            if account.last_synced_uid:
                status, data = imap_conn.uid("search", None, f"UID {account.last_synced_uid}:*")
            else:
                status, data = imap_conn.uid("search", None, search_criteria)
            if status != "OK":
                logger.warning("email_sync.search_failed", extra={"account_id": account_id})
                return 0
            uid_list = data[0].split() if data[0] else []
            max_uid = account.last_synced_uid
            for uid_bytes in uid_list:
                uid = uid_bytes.decode("utf-8")
                if uid == account.last_synced_uid:
                    continue
                status, msg_data = imap_conn.uid("fetch", uid, "(RFC822)")
                if status != "OK":
                    continue
                raw_email = msg_data[0][1]
                msg = email_lib.message_from_bytes(raw_email)
                message_id = msg.get("Message-ID", "")
                if not message_id:
                    message_id = f"{account_id}-{uid}"
                existing = db.query(EmailMessage).filter(
                    EmailMessage.email_account_id == account_id,
                    EmailMessage.message_id == message_id,
                ).first()
                if existing:
                    continue
                from_header = _decode_header_value(msg.get("From", ""))
                from_name, from_address = parseaddr(from_header)
                subject = _decode_header_value(msg.get("Subject", ""))
                to_header = msg.get("To", "")
                to_list = [addr.strip() for addr in to_header.split(",") if addr.strip()] if to_header else []
                cc_header = msg.get("Cc", "")
                cc_list = [addr.strip() for addr in cc_header.split(",") if addr.strip()] if cc_header else None
                date_str = msg.get("Date", "")
                try:
                    from email.utils import parsedate_to_datetime
                    received_at = parsedate_to_datetime(date_str) if date_str else datetime.utcnow()
                except Exception:
                    received_at = datetime.utcnow()
                body_text, body_html = _extract_body(msg)
                source_platform = _identify_platform(from_address)
                email_msg = EmailMessage(
                    email_account_id=account_id,
                    message_id=message_id,
                    thread_id=msg.get("X-GM-THRID"),
                    from_address=from_address,
                    from_name=from_name or None,
                    to_addresses=to_list,
                    cc_addresses=cc_list,
                    subject=subject,
                    body_text=body_text,
                    body_html=body_html,
                    received_at=received_at,
                    source_platform=source_platform,
                    processing_status="pending",
                )
                db.add(email_msg)
                synced_count += 1
                if max_uid is None or int(uid) > int(max_uid):
                    max_uid = uid
            db.commit()
            if max_uid and max_uid != account.last_synced_uid:
                account.last_synced_uid = max_uid
                account.last_synced_at = datetime.utcnow()
                db.commit()
    except imaplib.IMAP4.error as exc:
        logger.error("email_sync.imap_error", extra={"account_id": account_id, "error": str(exc)})
        raise
    logger.info("email_sync.completed", extra={"account_id": account_id, "synced_count": synced_count})
    return synced_count


def scheduled_email_sync_tick(db: Session) -> str:
    status = "success"
    accounts = due_email_accounts(db)
    if not accounts:
        return status
    logger.info("email_sync.tick", extra={"due_accounts": len(accounts)})
    for account in accounts:
        try:
            sync_emails_for_account(db, account.id)
        except Exception as exc:
            status = "partial_failed"
            logger.error("email_sync.account_failed", extra={"account_id": account.id, "error": str(exc)})
    try:
        from app.services.email_event_service import process_pending_email_events
        from app.services.email_parser_service import parse_pending_messages

        parsed_count = parse_pending_messages(db)
        matched_count = process_pending_email_events(db)
        logger.info(
            "email_sync.tick_processed",
            extra={"parsed_count": parsed_count, "matched_count": matched_count},
        )
    except Exception:
        status = "partial_failed"
        logger.exception("email_sync.tick_post_process_failed")
    return status
