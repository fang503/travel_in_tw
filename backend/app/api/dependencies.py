from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.core.access_control import has_permission
from app.db.session import get_db
from app.models import User
from app.services.auth_service import get_user_by_token
from app.services.user_service import list_accessible_platform_account_ids


def extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    scheme, _, credentials = authorization.partition(" ")
    if scheme.lower() != "bearer" or not credentials:
        return None
    return credentials.strip()


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    user = get_user_by_token(db, extract_bearer_token(authorization))
    if user is None:
        raise HTTPException(status_code=401, detail="Please login first")
    return user


def require_permission(permission: str) -> Callable[[User], User]:
    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if not has_permission(current_user.role, permission):
            raise HTTPException(status_code=403, detail="Permission denied")
        return current_user

    return dependency


def ensure_platform_account_access(db: Session, user: User, platform_account_id: int) -> None:
    accessible_ids = list_accessible_platform_account_ids(db, user)
    if accessible_ids is None:
        return
    if platform_account_id not in accessible_ids:
        raise HTTPException(status_code=403, detail="No access to this platform account")
