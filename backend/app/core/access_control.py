from __future__ import annotations

ROLE_ADMIN = "admin"
ROLE_OPERATOR = "operator"
ROLE_VENDOR = "vendor"

PERMISSION_DASHBOARD_VIEW = "dashboard.view"
PERMISSION_ORDERS_VIEW = "orders.view"
PERMISSION_ORDERS_EXPORT = "orders.export"
PERMISSION_PLATFORM_ACCOUNTS_READ = "platform_accounts.read"
PERMISSION_PLATFORM_ACCOUNTS_MANAGE = "platform_accounts.manage"
PERMISSION_IMPORTS_MANAGE = "imports.manage"
PERMISSION_FULFILLMENT_VIEW = "fulfillment.view"
PERMISSION_STATS_VIEW = "stats.view"
PERMISSION_EMAIL_MANAGE = "email.manage"
PERMISSION_SETTINGS_VIEW = "settings.view"
PERMISSION_AI_PREPROCESS_MANAGE = "ai_preprocess.manage"
PERMISSION_USERS_MANAGE = "users.manage"

ROLE_PERMISSIONS: dict[str, set[str]] = {
    ROLE_ADMIN: {
        PERMISSION_DASHBOARD_VIEW,
        PERMISSION_ORDERS_VIEW,
        PERMISSION_ORDERS_EXPORT,
        PERMISSION_PLATFORM_ACCOUNTS_READ,
        PERMISSION_PLATFORM_ACCOUNTS_MANAGE,
        PERMISSION_IMPORTS_MANAGE,
        PERMISSION_FULFILLMENT_VIEW,
        PERMISSION_STATS_VIEW,
        PERMISSION_EMAIL_MANAGE,
        PERMISSION_SETTINGS_VIEW,
        PERMISSION_AI_PREPROCESS_MANAGE,
        PERMISSION_USERS_MANAGE,
    },
    ROLE_OPERATOR: {
        PERMISSION_DASHBOARD_VIEW,
        PERMISSION_ORDERS_VIEW,
        PERMISSION_ORDERS_EXPORT,
        PERMISSION_PLATFORM_ACCOUNTS_READ,
        PERMISSION_IMPORTS_MANAGE,
        PERMISSION_FULFILLMENT_VIEW,
        PERMISSION_STATS_VIEW,
        PERMISSION_EMAIL_MANAGE,
        PERMISSION_SETTINGS_VIEW,
    },
    ROLE_VENDOR: {
        PERMISSION_DASHBOARD_VIEW,
        PERMISSION_ORDERS_VIEW,
        PERMISSION_ORDERS_EXPORT,
        PERMISSION_PLATFORM_ACCOUNTS_READ,
        PERMISSION_SETTINGS_VIEW,
    },
}


def normalize_role(role: str | None) -> str:
    normalized = (role or ROLE_VENDOR).strip().lower()
    if normalized in ROLE_PERMISSIONS:
        return normalized
    return ROLE_VENDOR


def get_permissions_for_role(role: str | None) -> list[str]:
    normalized = normalize_role(role)
    return sorted(ROLE_PERMISSIONS[normalized])


def has_permission(role: str | None, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS[normalize_role(role)]


def is_admin(role: str | None) -> bool:
    return normalize_role(role) == ROLE_ADMIN


def is_vendor(role: str | None) -> bool:
    return normalize_role(role) == ROLE_VENDOR
