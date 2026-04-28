from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class AuthUserRead(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    is_active: bool
    permissions: list[str]
    assigned_platform_account_ids: list[int]


class LoginResponse(AuthUserRead):
    token: str
    expires_at: str


class LogoutResponse(BaseModel):
    message: str


class UserSessionRead(BaseModel):
    id: int
    device_label: str
    ip_address: str | None
    user_agent: str | None
    created_at: str
    last_used_at: str
    expires_at: str
    is_current: bool


class RevokeSessionResponse(BaseModel):
    message: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class ChangePasswordResponse(BaseModel):
    message: str
