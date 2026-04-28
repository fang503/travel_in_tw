from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import AuditLog, User, UserSession

PASSWORD_PREFIX = "pbkdf2_sha256"
PASSWORD_ITERATIONS = 120_000


def is_password_hash(value: str | None) -> bool:
    return bool(value and value.startswith(f"{PASSWORD_PREFIX}$"))


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PASSWORD_ITERATIONS,
    ).hex()
    return f"{PASSWORD_PREFIX}${PASSWORD_ITERATIONS}${salt}${digest}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    if not stored_hash:
        return False
    if not is_password_hash(stored_hash):
        return secrets.compare_digest(password, stored_hash)

    try:
        _, iteration_text, salt, digest = stored_hash.split("$", 3)
        calculated = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iteration_text),
        ).hex()
    except (TypeError, ValueError):
        return False
    return hmac.compare_digest(calculated, digest)


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.username == username.strip()))
    if user is None or not bool(user.is_active if user.is_active is not None else True):
        return None
    if not verify_password(password, user.password_hash):
        return None

    if not is_password_hash(user.password_hash):
        user.password_hash = hash_password(password)
        db.commit()
        db.refresh(user)
    return user


def create_session(
    db: Session,
    user: User,
    *,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[str, datetime]:
    revoke_expired_sessions(db)
    raw_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=settings.session_ttl_hours)
    normalized_user_agent = normalize_optional_text(user_agent, 512)
    normalized_ip_address = normalize_optional_text(ip_address, 64)
    user.last_login_at = datetime.utcnow()
    db.add(
        UserSession(
            user_id=user.id,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            device_label=build_device_label(normalized_user_agent),
            user_agent=normalized_user_agent,
            ip_address=normalized_ip_address,
            expires_at=expires_at,
        )
    )
    db.add(
        AuditLog(
            actor=user.username,
            action="login",
            target_type="user",
            target_id=str(user.id),
            detail={"expires_at": expires_at.isoformat()},
            message=f"用户 {user.username} 登录系统",
        )
    )
    db.commit()
    return raw_token, expires_at


def revoke_session(db: Session, token: str) -> None:
    session = db.scalar(select(UserSession).where(UserSession.token_hash == hash_token(token)))
    if session is None:
        return
    db.delete(session)
    db.commit()


def revoke_session_by_id(db: Session, user: User, session_id: int) -> bool:
    session = db.scalar(
        select(UserSession).where(
            UserSession.id == session_id,
            UserSession.user_id == user.id,
        )
    )
    if session is None:
        return False
    db.delete(session)
    db.add(
        AuditLog(
            actor=user.username,
            action="revoke_session",
            target_type="user_session",
            target_id=str(session_id),
            detail={"device_label": session.device_label, "ip_address": session.ip_address},
            message=f"User {user.username} revoked a login session",
        )
    )
    db.commit()
    return True


def get_user_by_token(db: Session, token: str | None) -> User | None:
    if not token:
        return None

    revoke_expired_sessions(db)
    session = db.scalar(select(UserSession).where(UserSession.token_hash == hash_token(token)))
    if session is None or session.expires_at <= datetime.utcnow():
        return None

    session.last_used_at = datetime.utcnow()
    user = db.get(User, session.user_id)
    if user is None or not bool(user.is_active if user.is_active is not None else True):
        return None
    db.commit()
    db.refresh(user)
    return user


def list_active_sessions(db: Session, user: User, current_token: str | None) -> list[dict[str, object]]:
    revoke_expired_sessions(db)
    current_hash = hash_token(current_token) if current_token else None
    sessions = list(
        db.scalars(
            select(UserSession)
            .where(UserSession.user_id == user.id)
            .order_by(UserSession.last_used_at.desc(), UserSession.created_at.desc())
        )
    )
    return [
        {
            "id": session.id,
            "device_label": session.device_label or build_device_label(session.user_agent),
            "ip_address": session.ip_address,
            "user_agent": session.user_agent,
            "created_at": session.created_at.isoformat(),
            "last_used_at": session.last_used_at.isoformat(),
            "expires_at": session.expires_at.isoformat(),
            "is_current": session.token_hash == current_hash,
        }
        for session in sessions
    ]


def change_password(db: Session, user: User, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password_hash):
        raise ValueError("当前密码错误")

    user.password_hash = hash_password(new_password)
    user.last_password_changed_at = datetime.utcnow()
    db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    db.add(
        AuditLog(
            actor=user.username,
            action="change_password",
            target_type="user",
            target_id=str(user.id),
            detail={},
            message=f"用户 {user.username} 修改了密码",
        )
    )
    db.commit()


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def revoke_expired_sessions(db: Session) -> None:
    db.execute(delete(UserSession).where(UserSession.expires_at <= datetime.utcnow()))
    db.commit()


def normalize_optional_text(value: str | None, max_length: int) -> str | None:
    if not value:
        return None
    normalized = " ".join(value.strip().split())
    if not normalized:
        return None
    return normalized[:max_length]


def build_device_label(user_agent: str | None) -> str:
    if not user_agent:
        return "Unknown device"

    lowered = user_agent.lower()
    if "iphone" in lowered:
        device = "iPhone"
    elif "ipad" in lowered:
        device = "iPad"
    elif "android" in lowered:
        device = "Android"
    elif "windows" in lowered:
        device = "Windows"
    elif "mac os" in lowered or "macintosh" in lowered:
        device = "Mac"
    elif "linux" in lowered:
        device = "Linux"
    else:
        device = "Desktop"

    if "edg/" in lowered or "edge/" in lowered:
        browser = "Edge"
    elif "chrome/" in lowered and "chromium" not in lowered:
        browser = "Chrome"
    elif "firefox/" in lowered:
        browser = "Firefox"
    elif "safari/" in lowered and "chrome/" not in lowered:
        browser = "Safari"
    else:
        browser = "Browser"

    return f"{device} / {browser}"
