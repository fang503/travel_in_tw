from __future__ import annotations

import csv
from io import StringIO
from typing import Iterable

from app.models import Order


EXPORT_COLUMNS = [
    ("platform_order_id", "平台订单号"),
    ("supplier_order_id", "供应商订单号"),
    ("source_platform", "平台"),
    ("customer_name", "客户"),
    ("phone", "电话"),
    ("email", "邮箱"),
    ("product_name", "产品名称"),
    ("product_code", "产品编号"),
    ("package_name", "套餐"),
    ("travel_date", "出行日期"),
    ("pax", "人数"),
    ("amount", "金额"),
    ("currency", "币种"),
    ("status", "订单状态"),
    ("booked_at", "订购时间"),
    ("service_type", "服务类型"),
    ("flight_number", "航班号"),
    ("fulfillment_status", "履约状态"),
    ("remarks", "备注"),
]


def build_orders_csv(orders: Iterable[Order]) -> str:
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([label for _, label in EXPORT_COLUMNS])
    for order in orders:
        writer.writerow([format_export_value(getattr(order, field_name, None)) for field_name, _ in EXPORT_COLUMNS])
    return "\ufeff" + output.getvalue()


def format_export_value(value: object) -> str:
    if value is None:
        return ""
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)
