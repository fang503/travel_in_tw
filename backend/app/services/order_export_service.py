from __future__ import annotations

import csv
from io import BytesIO, StringIO
from typing import Iterable

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from app.models import Order


EXPORT_COLUMNS = [
    ("platform_order_id", "平台订单号"),
    ("supplier_order_id", "供应商订单号"),
    ("channel_order_id", "渠道订单号"),
    ("cart_id", "购物车ID"),
    ("source_platform", "平台"),
    ("customer_name", "客户"),
    ("customer_nationality", "国籍"),
    ("phone", "电话"),
    ("email", "邮箱"),
    ("product_name", "产品名称"),
    ("product_code", "产品编号"),
    ("package_name", "套餐"),
    ("spec_1", "规格1"),
    ("spec_2", "规格2"),
    ("spec_3", "规格3"),
    ("travel_date", "出行日期"),
    ("quantity", "数量"),
    ("adult_count", "成人数"),
    ("child_count", "儿童数"),
    ("unit", "单位"),
    ("pax", "人数"),
    ("amount", "金额"),
    ("currency", "币种"),
    ("status", "订单状态"),
    ("booked_at", "订购时间"),
    ("service_type", "服务类型"),
    ("service_direction", "服务方向"),
    ("airport_code", "机场代码"),
    ("airport_name", "机场名称"),
    ("flight_number", "航班号"),
    ("arrival_date", "抵达日期"),
    ("arrival_time", "抵达时间"),
    ("departure_date", "离境日期"),
    ("departure_time", "离境时间"),
    ("contact_channel", "联系渠道"),
    ("contact_value", "联系方式"),
    ("fulfillment_status", "履约状态"),
    ("visa_option", "签证选项"),
    ("visa_valid_from", "签证有效起始日"),
    ("visa_submission_date", "签证送件日"),
    ("visa_issuance_date", "签证签发日"),
    ("source_file_name", "来源文件"),
    ("remarks", "备注"),
    ("traveler_names", "旅客姓名列表"),
    ("traveler_passport_names", "旅客护照名列表"),
    ("traveler_nationalities", "旅客国籍列表"),
    ("flight_segments", "航班列表"),
    ("fulfillment_service_type", "履约服务类型"),
    ("fulfillment_assignees", "履约负责人"),
    ("fulfillment_notes", "履约备注"),
    ("updated_at", "更新时间"),
]


def build_orders_csv(orders: Iterable[Order]) -> str:
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([label for _, label in EXPORT_COLUMNS])
    for order in orders:
        writer.writerow([format_export_value(resolve_export_value(order, field_name)) for field_name, _ in EXPORT_COLUMNS])
    return "\ufeff" + output.getvalue()


def build_orders_xlsx(orders: Iterable[Order]) -> bytes:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "订单数据"

    headers = [label for _, label in EXPORT_COLUMNS]
    worksheet.append(headers)

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    header_font = Font(name="Arial", bold=True, color="1F2937")
    body_font = Font(name="Arial", color="111827")
    for cell in worksheet[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for order in orders:
        worksheet.append([format_export_value(resolve_export_value(order, field_name)) for field_name, _ in EXPORT_COLUMNS])

    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    for column_cells in worksheet.columns:
        max_length = max(len(format_export_value(cell.value)) for cell in column_cells)
        worksheet.column_dimensions[column_cells[0].column_letter].width = min(max(max_length + 2, 10), 36)

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


FULFILLMENT_FAST_TRACK_COLUMNS = [
    ("platform_order_id", "订单号"),
    ("source_platform", "平台"),
    ("customer_name", "旅客"),
    ("customer_nationality", "国籍"),
    ("phone", "电话"),
    ("email", "邮箱"),
    ("product_name", "产品名称"),
    ("package_name", "通关服务"),
    ("service_direction", "入出境"),
    ("airport_code", "机场代码"),
    ("airport_name", "机场"),
    ("flight_number", "航班号"),
    ("arrival_date", "抵达日期"),
    ("arrival_time", "抵达时间"),
    ("departure_date", "出发日期"),
    ("departure_time", "出发时间"),
    ("travel_date", "出行日期"),
    ("pax", "人数"),
    ("fulfillment_status", "履约状态"),
    ("contact_value", "联系方式"),
    ("traveler_names", "旅客名单"),
    ("traveler_passport_names", "护照姓名"),
    ("flight_segments", "航班明细"),
    ("remarks", "备注"),
]

FULFILLMENT_VISA_COLUMNS = [
    ("platform_order_id", "订单号"),
    ("source_platform", "平台"),
    ("customer_name", "申请人"),
    ("customer_nationality", "国籍"),
    ("phone", "电话"),
    ("email", "邮箱"),
    ("product_name", "产品名称"),
    ("package_name", "套餐"),
    ("visa_option", "签证方案"),
    ("visa_valid_from", "生效日"),
    ("visa_submission_date", "送件日"),
    ("visa_issuance_date", "回件日"),
    ("travel_date", "出行日期"),
    ("pax", "人数"),
    ("amount", "金额"),
    ("currency", "币种"),
    ("fulfillment_status", "履约状态"),
    ("contact_value", "联系方式"),
    ("traveler_names", "申请人名单"),
    ("traveler_nationalities", "申请人国籍"),
    ("remarks", "备注"),
]


def build_fulfillment_workbook(
    fast_track_orders: Iterable[Order] | None = None,
    visa_orders: Iterable[Order] | None = None,
) -> bytes:
    workbook = Workbook()
    workbook.remove(workbook.active)

    if fast_track_orders is not None:
        add_orders_sheet(workbook, "通关服务", FULFILLMENT_FAST_TRACK_COLUMNS, fast_track_orders)
    if visa_orders is not None:
        add_orders_sheet(workbook, "签证服务", FULFILLMENT_VISA_COLUMNS, visa_orders)
    if not workbook.sheetnames:
        add_orders_sheet(workbook, "履约数据", FULFILLMENT_FAST_TRACK_COLUMNS, [])

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()


def add_orders_sheet(workbook: Workbook, title: str, columns: list[tuple[str, str]], orders: Iterable[Order]) -> None:
    worksheet = workbook.create_sheet(title=title[:31])
    worksheet.append([label for _, label in columns])

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    header_font = Font(name="Arial", bold=True, color="1F2937")
    body_font = Font(name="Arial", color="111827")
    for cell in worksheet[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for order in orders:
        worksheet.append([format_export_value(resolve_export_value(order, field_name)) for field_name, _ in columns])

    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    for column_cells in worksheet.columns:
        max_length = max(len(format_export_value(cell.value)) for cell in column_cells)
        worksheet.column_dimensions[column_cells[0].column_letter].width = min(max(max_length + 2, 10), 36)


def resolve_export_value(order: Order, field_name: str) -> object:
    if field_name == "traveler_names":
        return join_values(traveler.full_name for traveler in order.travelers)
    if field_name == "traveler_passport_names":
        return join_values(traveler.passport_name for traveler in order.travelers)
    if field_name == "traveler_nationalities":
        return join_values(traveler.nationality for traveler in order.travelers)
    if field_name == "flight_segments":
        return join_values(format_flight_segment(flight) for flight in order.flights)
    if field_name == "fulfillment_service_type":
        return order.fulfillment.service_type if order.fulfillment else None
    if field_name == "fulfillment_assignees":
        if not order.fulfillment:
            return None
        return join_values([order.fulfillment.submitted_by, order.fulfillment.received_by])
    if field_name == "fulfillment_notes":
        return order.fulfillment.notes if order.fulfillment else None
    return getattr(order, field_name, None)


def join_values(values: Iterable[object]) -> str:
    return "; ".join(format_export_value(value) for value in values if format_export_value(value))


def format_flight_segment(flight: object) -> str:
    parts = [
        getattr(flight, "segment_type", None),
        getattr(flight, "airport_code", None),
        getattr(flight, "airport_name", None),
        getattr(flight, "flight_number", None),
        getattr(flight, "flight_date", None),
        getattr(flight, "flight_time", None),
    ]
    return " ".join(format_export_value(part) for part in parts if format_export_value(part))


def format_export_value(value: object) -> str:
    if value is None:
        return ""
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)
