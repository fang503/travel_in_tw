from __future__ import annotations

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.access_control import get_permissions_for_role, is_admin, normalize_role
from app.models import AuditLog, PlatformAccount, User, UserPlatformAccount, UserSession
from app.schemas.auth import AuthUserRead
from app.schemas.user_management import UserManageRead
from app.services.auth_service import hash_password


def list_user_platform_account_ids(db: Session, user_id: int) -> list[int]:
    stmt = (
        select(UserPlatformAccount.platform_account_id)
        .where(UserPlatformAccount.user_id == user_id)
        .order_by(UserPlatformAccount.platform_account_id.asc())
    )
    return [int(item) for item in db.scalars(stmt)]


def list_accessible_platform_account_ids(db: Session, user: User) -> list[int] | None:
    if is_admin(user.role) or normalize_role(user.role) == "operator":
        return None
    return list_user_platform_account_ids(db, user.id)


def build_auth_user_read(db: Session, user: User) -> AuthUserRead:
    return AuthUserRead(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        role=normalize_role(user.role),
        is_active=bool(user.is_active if user.is_active is not None else True),
        permissions=get_permissions_for_role(user.role),
        assigned_platform_account_ids=list_user_platform_account_ids(db, user.id),
    )


def list_users(db: Session) -> list[UserManageRead]:
    users = list(db.scalars(select(User).order_by(User.id.asc())))
    return [build_user_manage_read(db, user) for user in users]


def build_user_manage_read(db: Session, user: User) -> UserManageRead:
    return UserManageRead(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        role=normalize_role(user.role),
        is_active=bool(user.is_active if user.is_active is not None else True),
        assigned_platform_account_ids=list_user_platform_account_ids(db, user.id),
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        last_password_changed_at=user.last_password_changed_at,
    )


def set_user_platform_accounts(db: Session, user_id: int, platform_account_ids: list[int]) -> list[int]:
    normalized_ids = sorted({int(item) for item in platform_account_ids})
    if normalized_ids:
        existing_ids = {
            int(item)
            for item in db.scalars(
                select(PlatformAccount.id).where(PlatformAccount.id.in_(normalized_ids))
            )
        }
        missing_ids = [item for item in normalized_ids if item not in existing_ids]
        if missing_ids:
            raise ValueError(f"Platform accounts not found: {', '.join(str(item) for item in missing_ids)}")

    db.execute(delete(UserPlatformAccount).where(UserPlatformAccount.user_id == user_id))
    for platform_account_id in normalized_ids:
        db.add(UserPlatformAccount(user_id=user_id, platform_account_id=platform_account_id))
    db.flush()
    return normalized_ids


def create_user(
    db: Session,
    *,
    username: str,
    full_name: str,
    role: str,
    password: str,
    is_active: bool,
    assigned_platform_account_ids: list[int],
    actor: str,
) -> UserManageRead:
    existing = db.scalar(select(User).where(User.username == username.strip()))
    if existing is not None:
        raise ValueError("Username already exists")

    user = User(
        username=username.strip(),
        full_name=full_name.strip(),
        password_hash=hash_password(password),
        role=normalize_role(role),
        is_active=is_active,
        last_password_changed_at=datetime.utcnow(),
    )
    db.add(user)
    db.flush()
    assigned_ids = set_user_platform_accounts(db, user.id, assigned_platform_account_ids)
    db.add(
        AuditLog(
            actor=actor,
            action="create_user",
            target_type="user",
            target_id=str(user.id),
            detail={
                "role": user.role,
                "is_active": user.is_active,
                "assigned_platform_account_ids": assigned_ids,
            },
            message=f"Created user {user.username}",
        )
    )
    db.commit()
    db.refresh(user)
    return build_user_manage_read(db, user)


def update_user(
    db: Session,
    *,
    user_id: int,
    full_name: str,
    role: str,
    password: str | None,
    is_active: bool,
    assigned_platform_account_ids: list[int],
    actor: str,
) -> UserManageRead:
    user = db.get(User, user_id)
    if user is None:
        raise ValueError("User not found")

    user.full_name = full_name.strip()
    user.role = normalize_role(role)
    was_active = bool(user.is_active if user.is_active is not None else True)
    user.is_active = is_active
    if password:
        user.password_hash = hash_password(password)
        user.last_password_changed_at = datetime.utcnow()
        db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    elif was_active and not is_active:
        db.execute(delete(UserSession).where(UserSession.user_id == user.id))

    assigned_ids = set_user_platform_accounts(db, user.id, assigned_platform_account_ids)
    db.add(
        AuditLog(
            actor=actor,
            action="update_user",
            target_type="user",
            target_id=str(user.id),
            detail={
                "role": user.role,
                "is_active": user.is_active,
                "assigned_platform_account_ids": assigned_ids,
                "password_updated": bool(password),
            },
            message=f"Updated user {user.username}",
        )
    )
    db.commit()
    db.refresh(user)
    return build_user_manage_read(db, user)
