from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


RoleCode = Literal["admin", "operator", "vendor"]


class UserManageCreate(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    full_name: str = Field(min_length=1, max_length=100)
    role: RoleCode
    password: str = Field(min_length=8, max_length=128)
    is_active: bool = True
    assigned_platform_account_ids: list[int] = Field(default_factory=list)


class UserManageUpdate(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    role: RoleCode
    password: str | None = Field(default=None, min_length=8, max_length=128)
    is_active: bool = True
    assigned_platform_account_ids: list[int] = Field(default_factory=list)


class UserManageRead(BaseModel):
    id: int
    username: str
    full_name: str
    role: RoleCode
    is_active: bool
    assigned_platform_account_ids: list[int]
    created_at: datetime
    last_login_at: datetime | None
    last_password_changed_at: datetime | None

