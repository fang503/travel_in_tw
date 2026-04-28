from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models import Order, OrderChangeLog, PlatformAccount
from app.schemas.order_stats import (
    OrderStatsKpi,
    OrderStatsOrderTrendPoint,
    OrderStatsOverviewResponse,
    RecentOrderChangeItem,
)

CHANGE_FIELD_LABELS = {
    "supplier_order_id": "供应商订单号",
    "customer_name": "客户",
    "phone": "电话",
    "email": "邮箱",
    "product_name": "产品名称",
    "product_code": "产品编号",
    "travel_date": "出行日期",
    "pax": "订单人数",
    "amount": "金额",
    "currency": "币种",
    "status": "订单状态",
    "booked_at": "订购时间",
    "remarks": "备注",
}


def get_order_stats_overview(
    db: Session,
    *,
    days: int = 30,
    accessible_platform_account_ids: list[int] | None = None,
    platform_account_id: int | None = None,
    source_platform: str | None = None,
    change_source_platform: str | None = None,
    change_type: str | None = None,
    booked_date_from: date | None = None,
    booked_date_to: date | None = None,
    travel_date_from: date | None = None,
    travel_date_to: date | None = None,
) -> OrderStatsOverviewResponse:
    effective_platform = change_source_platform or source_platform
    filtered_accounts = [
        account
        for account in db.scalars(select(PlatformAccount).order_by(PlatformAccount.id.desc()))
        if (
            accessible_platform_account_ids is None
            or account.id in accessible_platform_account_ids
        )
        if (platform_account_id is None or account.id == platform_account_id)
        and (not effective_platform or account.source_platform == effective_platform)
    ]
    account_ids = [account.id for account in filtered_accounts]
    orders_stmt = select(Order).order_by(desc(Order.updated_at))

    if account_ids:
        orders_stmt = orders_stmt.where(Order.platform_account_id.in_(account_ids))
    else:
        return empty_overview(
            *resolve_trend_window(
                days,
                booked_date_from,
                booked_date_to,
                travel_date_from,
                travel_date_to,
            )
        )

    if booked_date_from:
        orders_stmt = orders_stmt.where(Order.booked_at >= datetime.combine(booked_date_from, time.min))

    if booked_date_to:
        orders_stmt = orders_stmt.where(Order.booked_at < datetime.combine(booked_date_to + timedelta(days=1), time.min))

    if travel_date_from:
        orders_stmt = orders_stmt.where(Order.travel_date >= travel_date_from)

    if travel_date_to:
        orders_stmt = orders_stmt.where(Order.travel_date <= travel_date_to)

    orders = list(db.scalars(orders_stmt))
    if not orders:
        return empty_overview(
            *resolve_trend_window(
                days,
                booked_date_from,
                booked_date_to,
                travel_date_from,
                travel_date_to,
            )
        )

    change_logs_stmt = (
        select(OrderChangeLog, Order.platform_order_id, Order.source_platform, Order.id)
        .join(Order, Order.id == OrderChangeLog.order_id)
        .order_by(desc(OrderChangeLog.created_at))
    )

    if platform_account_id is not None:
        change_logs_stmt = change_logs_stmt.where(Order.platform_account_id == platform_account_id)

    if effective_platform:
        change_logs_stmt = change_logs_stmt.where(Order.source_platform == effective_platform)

    if change_type:
        change_logs_stmt = change_logs_stmt.where(OrderChangeLog.change_type == change_type.strip().lower())

    if booked_date_from:
        change_logs_stmt = change_logs_stmt.where(Order.booked_at >= datetime.combine(booked_date_from, time.min))

    if booked_date_to:
        change_logs_stmt = change_logs_stmt.where(Order.booked_at < datetime.combine(booked_date_to + timedelta(days=1), time.min))

    if travel_date_from:
        change_logs_stmt = change_logs_stmt.where(Order.travel_date >= travel_date_from)

    if travel_date_to:
        change_logs_stmt = change_logs_stmt.where(Order.travel_date <= travel_date_to)

    change_logs = list(db.execute(change_logs_stmt))
    if change_type:
        filtered_order_ids = {order_id for _, _, _, order_id in change_logs}
        if not filtered_order_ids:
            return empty_overview(
                *resolve_trend_window(
                    days,
                    booked_date_from,
                    booked_date_to,
                    travel_date_from,
                    travel_date_to,
                )
            )
        orders = [order for order in orders if order.id in filtered_order_ids]

    prefer_travel_trend = bool(travel_date_from or travel_date_to) and not bool(booked_date_from or booked_date_to)
    trend_start_date, trend_days = resolve_trend_window(
        days,
        booked_date_from,
        booked_date_to,
        travel_date_from,
        travel_date_to,
    )
    order_trend_map = build_empty_order_trend_map(trend_start_date, trend_days)

    for order in orders:
        order_day = resolve_order_trend_date(order, prefer_travel_trend)
        if order_day and order_day in order_trend_map:
            order_trend_map[order_day]["total_orders"] += 1
            normalized_status = str(order.status or "").lower()
            if "confirm" in normalized_status or "complete" in normalized_status or "process" in normalized_status:
                order_trend_map[order_day]["confirmed_orders"] += 1
            if "cancel" in normalized_status:
                order_trend_map[order_day]["cancelled_orders"] += 1

    recent_order_changes = [
        RecentOrderChangeItem(
            created_at=change_log.created_at,
            change_type=change_log.change_type,
            platform_order_id=platform_order_id,
            source_platform=order_source_platform,
            change_summary=build_change_summary(change_log.change_type, change_log.changed_fields),
        )
        for change_log, platform_order_id, order_source_platform, _ in change_logs[:20]
    ]

    total_orders = len(orders)
    confirmed_orders = sum(
        1
        for order in orders
        if "confirm" in str(order.status or "").lower()
        or "complete" in str(order.status or "").lower()
        or "process" in str(order.status or "").lower()
    )
    cancelled_orders = sum(1 for order in orders if "cancel" in str(order.status or "").lower())
    changed_orders = len(change_logs)
    pending_orders = sum(1 for order in orders if "pending" in str(order.status or "").lower())
    unique_products = len({order.product_name for order in orders if order.product_name})

    return OrderStatsOverviewResponse(
        kpis=[
            OrderStatsKpi(label="total_orders", value=total_orders, note="当前筛选范围内订单总数"),
            OrderStatsKpi(label="confirmed_orders", value=confirmed_orders, note="已确认订单数"),
            OrderStatsKpi(label="cancelled_orders", value=cancelled_orders, note="已取消订单数"),
            OrderStatsKpi(label="pending_orders", value=pending_orders, note="待处理订单数"),
            OrderStatsKpi(label="changed_orders", value=changed_orders, note="订单变更记录数"),
            OrderStatsKpi(label="unique_products", value=unique_products, note="涉及产品数"),
        ],
        order_trend=[
            OrderStatsOrderTrendPoint(date=day, **metrics)
            for day, metrics in order_trend_map.items()
        ],
        recent_order_changes=recent_order_changes,
    )


def build_empty_order_trend_map(start_date: date, days: int) -> dict[date, dict[str, int]]:
    return {
        start_date + timedelta(days=offset): {
            "total_orders": 0,
            "confirmed_orders": 0,
            "cancelled_orders": 0,
        }
        for offset in range(days)
    }


def as_date(value: datetime | None) -> date | None:
    if value is None:
        return None
    return value.date()


def empty_overview(trend_start_date: date, trend_days: int) -> OrderStatsOverviewResponse:
    return OrderStatsOverviewResponse(
        kpis=[
            OrderStatsKpi(label="total_orders", value=0, note="当前筛选范围内订单总数"),
            OrderStatsKpi(label="confirmed_orders", value=0, note="已确认订单数"),
            OrderStatsKpi(label="cancelled_orders", value=0, note="已取消订单数"),
            OrderStatsKpi(label="pending_orders", value=0, note="待处理订单数"),
            OrderStatsKpi(label="changed_orders", value=0, note="订单变更记录数"),
            OrderStatsKpi(label="unique_products", value=0, note="涉及产品数"),
        ],
        order_trend=[OrderStatsOrderTrendPoint(date=trend_start_date + timedelta(days=offset)) for offset in range(trend_days)],
        recent_order_changes=[],
    )


def resolve_trend_window(
    days: int,
    booked_date_from: date | None,
    booked_date_to: date | None,
    travel_date_from: date | None,
    travel_date_to: date | None,
) -> tuple[date, int]:
    today = datetime.utcnow().date()
    primary_from = booked_date_from or travel_date_from
    primary_to = booked_date_to or travel_date_to
    if primary_from and primary_to and primary_from <= primary_to:
        return primary_from, (primary_to - primary_from).days + 1
    if primary_from and not primary_to:
        return primary_from, max(days, 1)
    if primary_to and not primary_from:
        start_date = primary_to - timedelta(days=max(days - 1, 0))
        return start_date, days
    start_date = today - timedelta(days=max(days - 1, 0))
    return start_date, days


def resolve_order_trend_date(order: Order, prefer_travel_trend: bool) -> date | None:
    if prefer_travel_trend:
        return order.travel_date or as_date(order.booked_at)
    return as_date(order.booked_at) or order.travel_date


def build_change_summary(change_type: str, changed_fields: dict) -> str:
    if change_type == "created":
        return "首次创建订单"

    if not changed_fields:
        return "状态变更"

    lines = []
    for field_name, values in changed_fields.items():
        if not isinstance(values, dict):
            continue
        label = CHANGE_FIELD_LABELS.get(field_name, field_name)
        old_value = format_change_value(values.get("old"))
        new_value = format_change_value(values.get("new"))
        lines.append(f"{label}: {old_value} -> {new_value}")

    return "\n".join(lines) if lines else "状态变更"


def format_change_value(value: object) -> str:
    if value is None or value == "":
        return "-"

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, (int, float)):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    if isinstance(value, str):
        parsed_datetime = parse_iso_datetime(value)
        if parsed_datetime:
            return parsed_datetime.strftime("%Y/%m/%d %H:%M")
        parsed_date = parse_iso_date(value)
        if parsed_date:
            return parsed_date.strftime("%Y/%m/%d")
        return value

    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


def parse_iso_datetime(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def parse_iso_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None
