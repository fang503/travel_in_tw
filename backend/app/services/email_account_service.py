import imaplib
import smtplib
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.models.email_account import EmailAccount
from app.services.email_crypto import decrypt_password, encrypt_password

logger = get_logger(__name__)


def _get_encryption_key() -> str:
    key = settings.email_encryption_key
    if not key:
        raise ValueError("EMAIL_ENCRYPTION_KEY 未配置，无法使用邮件管理功能")
    return key


def list_email_accounts(db: Session) -> list[EmailAccount]:
    return db.query(EmailAccount).order_by(EmailAccount.id).all()


def get_email_account(db: Session, account_id: int) -> EmailAccount | None:
    return db.query(EmailAccount).filter(EmailAccount.id == account_id).first()


def create_email_account(db: Session, data: dict) -> EmailAccount:
    enc_key = _get_encryption_key()
    data["imap_password_encrypted"] = encrypt_password(data.pop("imap_password"), enc_key)
    data["smtp_password_encrypted"] = encrypt_password(data.pop("smtp_password"), enc_key)
    if "is_active" not in data:
        data["is_active"] = True
    account = EmailAccount(**data)
    db.add(account)
    db.commit()
    db.refresh(account)
    logger.info("email_account.created", extra={"email_address": account.email_address, "account_id": account.id})
    return account


def update_email_account(db: Session, account_id: int, data: dict) -> EmailAccount:
    account = get_email_account(db, account_id)
    if account is None:
        raise ValueError(f"邮箱账号 {account_id} 不存在")
    enc_key = _get_encryption_key()
    if "imap_password" in data and data["imap_password"]:
        data["imap_password_encrypted"] = encrypt_password(data.pop("imap_password"), enc_key)
    else:
        data.pop("imap_password", None)
    if "smtp_password" in data and data["smtp_password"]:
        data["smtp_password_encrypted"] = encrypt_password(data.pop("smtp_password"), enc_key)
    else:
        data.pop("smtp_password", None)
    for key, value in data.items():
        if value is not None:
            setattr(account, key, value)
    db.commit()
    db.refresh(account)
    logger.info("email_account.updated", extra={"account_id": account_id})
    return account


def delete_email_account(db: Session, account_id: int) -> None:
    account = get_email_account(db, account_id)
    if account is None:
        raise ValueError(f"邮箱账号 {account_id} 不存在")
    db.delete(account)
    db.commit()
    logger.info("email_account.deleted", extra={"account_id": account_id})


def test_email_connection(imap_host: str, imap_port: int, imap_username: str, imap_password: str,
                          smtp_host: str, smtp_port: int, smtp_username: str, smtp_password: str) -> dict:
    result = {"imap_ok": False, "imap_error": None, "smtp_ok": False, "smtp_error": None}
    try:
        with imaplib.IMAP4_SSL(imap_host, imap_port) as imap_conn:
            imap_conn.login(imap_username, imap_password)
            imap_conn.select("INBOX", readonly=True)
        result["imap_ok"] = True
    except Exception as exc:
        result["imap_error"] = str(exc)
    try:
        with smtplib.SMTP(smtp_host, smtp_port) as smtp_conn:
            smtp_conn.ehlo()
            smtp_conn.starttls()
            smtp_conn.ehlo()
            smtp_conn.login(smtp_username, smtp_password)
        result["smtp_ok"] = True
    except Exception as exc:
        result["smtp_error"] = str(exc)
    return result


def get_imap_password(db: Session, account: EmailAccount) -> str:
    enc_key = _get_encryption_key()
    return decrypt_password(account.imap_password_encrypted, enc_key)


def get_smtp_password(db: Session, account: EmailAccount) -> str:
    enc_key = _get_encryption_key()
    return decrypt_password(account.smtp_password_encrypted, enc_key)


def due_email_accounts(db: Session) -> list[EmailAccount]:
    now = datetime.utcnow()
    accounts = db.query(EmailAccount).filter(
        EmailAccount.is_active == True,
        EmailAccount.sync_enabled == True,
    ).all()
    due = []
    for account in accounts:
        if account.last_synced_at is None:
            due.append(account)
            continue
        elapsed_minutes = (now - account.last_synced_at).total_seconds() / 60
        if elapsed_minutes >= account.sync_interval_minutes:
            due.append(account)
    return due
