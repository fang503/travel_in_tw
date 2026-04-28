from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook


@dataclass
class ParsedException:
    exception_type: str
    message: str
    row_number: int | None
    raw_payload: dict[str, Any]
    severity: str = "warning"


@dataclass
class NormalizedOrder:
    source_platform: str
    platform_order_id: str
    supplier_order_id: str | None
    customer_name: str | None
    phone: str | None
    email: str | None
    product_name: str | None
    product_code: str | None
    travel_date: date | None
    pax: int | None
    amount: Decimal | None
    currency: str | None
    status: str | None
    booked_at: datetime | None
    remarks: str | None
    raw_payload: dict[str, Any]


KKDAY_SHEET_KEYWORDS = ["kkday"]
KLOOK_SHEET_KEYWORDS = ["klook"]
REZIO_SALES_SHEET_KEYWORDS = ["rezio", "銷售報告", "销售报告"]
REZIO_TRAVELLER_SHEET_KEYWORDS = ["rezio", "旅客資訊", "旅客信息", "旅客资讯"]

KKDAY_REQUIRED_COLUMNS = ["訂單編號", "訂單狀態", "出發日期", "訂購日期", "商品名稱", "數量"]
KLOOK_REQUIRED_COLUMNS = ["订票時間", "使用時間", "訂單編號", "活動名稱", "方案名稱", "預訂人姓名", "訂單狀態"]
REZIO_SALES_REQUIRED_COLUMNS = ["下訂時間(瀏覽器時間)", "出發時間(當地時間)", "訂單編號", "訂單狀態", "行程名稱", "套餐選項"]
REZIO_TRAVELLER_REQUIRED_COLUMNS = ["下訂時間", "出發時間", "訂單編號", "狀態", "行程名稱", "套餐選項", "旅客"]


def parse_platform_file(platform: str, file_path: Path) -> tuple[list[NormalizedOrder], list[ParsedException]]:
    normalized_platform = platform.strip().lower()
    if normalized_platform == "kkday":
        return parse_kkday_file(file_path)
    if normalized_platform == "klook":
        return parse_klook_file(file_path)
    if normalized_platform == "rezio":
        return parse_rezio_file(file_path)
    raise ValueError(f"unsupported platform: {platform}")


def parse_kkday_file(file_path: Path) -> tuple[list[NormalizedOrder], list[ParsedException]]:
    records = load_records(file_path, KKDAY_REQUIRED_COLUMNS, KKDAY_SHEET_KEYWORDS)
    orders: list[NormalizedOrder] = []
    exceptions: list[ParsedException] = []

    for row_number, payload in records:
        order_id = payload.get("訂單編號")
        if not order_id:
            exceptions.append(ParsedException("missing_order_id", "缺少 KKday 訂單編號", row_number, payload, "error"))
            continue

        product_name = payload.get("商品名稱")
        if not product_name:
            exceptions.append(ParsedException("missing_product_name", "缺少 KKday 商品名稱", row_number, payload))
            continue

        pax = first_int(payload.get("數量"))
        if pax is None:
            pax = sum_ints(payload.get("成人"), payload.get("兒童"))

        remarks = join_texts(
            payload.get("備註"),
            payload.get("套餐名稱"),
            payload.get("規格一"),
            payload.get("規格二"),
            payload.get("規格三"),
        )

        orders.append(
            NormalizedOrder(
                source_platform="KKday",
                platform_order_id=order_id,
                supplier_order_id=payload.get("供應商訂單編號") or None,
                customer_name=payload.get("訂購人") or None,
                phone=payload.get("訂購人電話") or None,
                email=payload.get("聯絡信箱") or None,
                product_name=product_name,
                product_code=payload.get("商品編號") or None,
                travel_date=parse_date(payload.get("出發日期")),
                pax=pax,
                amount=None,
                currency=None,
                status=normalize_status(payload.get("訂單狀態")),
                booked_at=parse_datetime(payload.get("訂購日期")),
                remarks=remarks,
                raw_payload=payload,
            )
        )

    return orders, exceptions


def parse_klook_file(file_path: Path) -> tuple[list[NormalizedOrder], list[ParsedException]]:
    records = load_records(file_path, KLOOK_REQUIRED_COLUMNS, KLOOK_SHEET_KEYWORDS)
    grouped_rows: list[tuple[int, list[dict[str, str]]]] = []
    exceptions: list[ParsedException] = []
    current_rows: list[dict[str, str]] = []
    current_row_number: int | None = None

    for row_number, payload in records:
        order_id = payload.get("訂單編號")
        if order_id:
            if current_rows and current_row_number is not None:
                grouped_rows.append((current_row_number, current_rows))
            current_rows = [payload]
            current_row_number = row_number
            continue

        if current_rows:
            current_rows.append(payload)
            continue

        exceptions.append(ParsedException("missing_order_id", "缺少 Klook 訂單編號", row_number, payload, "error"))

    if current_rows and current_row_number is not None:
        grouped_rows.append((current_row_number, current_rows))

    orders: list[NormalizedOrder] = []
    for row_number, group in grouped_rows:
        primary_row = group[0]
        order_id = primary_row.get("訂單編號")
        if not order_id:
            exceptions.append(ParsedException("missing_order_id", "缺少 Klook 訂單編號", row_number, primary_row, "error"))
            continue

        product_name = join_texts(primary_row.get("活動名稱"), primary_row.get("方案名稱"))
        if not product_name:
            exceptions.append(ParsedException("missing_product_name", "缺少 Klook 商品名稱", row_number, primary_row))
            continue

        phone = first_non_empty(*[row.get("10010008-手機號碼") for row in group], *[find_phone_in_row(row) for row in group])
        email = first_non_empty(*[find_email_in_row(row) for row in group])
        pax = len(group) if len(group) > 1 else first_int(primary_row.get("預訂天數")) or 1

        merged_notes = [
            join_texts(
                row.get("備註"),
                row.get("10502438-備註"),
                row.get("10502451-備註"),
                row.get("10502579-備註"),
                row.get("10502587-備註"),
                row.get("10502605-備註"),
                row.get("10502610-備註"),
                row.get("10502970-備註"),
                row.get("10502998-備註"),
            )
            for row in group
        ]
        flight_codes = [
            first_non_empty(
                row.get("10502436-航班編號"),
                row.get("10502449-航班編號"),
                row.get("10502577-航班編號"),
                row.get("10502585-航班編號"),
                row.get("10502603-航班編號"),
                row.get("10502608-航班編號"),
                row.get("10502968-航班編號"),
                row.get("10502996-航班編號"),
                row.get("10504984-航班代號"),
                row.get("10505033-航班代號"),
                row.get("10505036-航班代號"),
                row.get("10505038-航班代號"),
                row.get("10505040-航班代號"),
                row.get("10505042-航班代號"),
                row.get("10505044-航班代號"),
            )
            for row in group
        ]
        unit_amount = parse_decimal(primary_row.get("單價 (TWD)"))
        amount = unit_amount * pax if unit_amount is not None and pax is not None else unit_amount
        travellers = build_klook_travellers(group)
        raw_payload = {
            "primary_row": primary_row,
            "merged_rows": group[1:],
            "travellers": travellers,
            "flight_codes": unique_values(flight_codes),
        }

        orders.append(
            NormalizedOrder(
                source_platform="Klook",
                platform_order_id=order_id,
                supplier_order_id=None,
                customer_name=primary_row.get("預訂人姓名") or None,
                phone=phone,
                email=email,
                product_name=product_name,
                product_code=None,
                travel_date=parse_date(primary_row.get("使用時間")),
                pax=pax,
                amount=amount,
                currency="TWD",
                status=normalize_status(primary_row.get("訂單狀態")),
                booked_at=parse_datetime(primary_row.get("订票時間")),
                remarks=join_texts(*merged_notes),
                raw_payload=raw_payload,
            )
        )

    return orders, exceptions


def parse_rezio_file(file_path: Path) -> tuple[list[NormalizedOrder], list[ParsedException]]:
    sales_records = load_records(file_path, REZIO_SALES_REQUIRED_COLUMNS, REZIO_SALES_SHEET_KEYWORDS, allow_missing=True)
    traveller_records = load_records(
        file_path,
        REZIO_TRAVELLER_REQUIRED_COLUMNS,
        REZIO_TRAVELLER_SHEET_KEYWORDS,
        allow_missing=True,
    )
    exceptions: list[ParsedException] = []
    sales_map: dict[str, tuple[int, dict[str, str]]] = {}
    traveller_map: dict[str, list[tuple[int, dict[str, str]]]] = {}

    for row_number, payload in sales_records:
        order_id = payload.get("訂單編號")
        if not order_id:
            exceptions.append(ParsedException("missing_order_id", "缺少 Rezio 銷售訂單編號", row_number, payload, "error"))
            continue
        sales_map[order_id] = (row_number, payload)

    for row_number, payload in traveller_records:
        order_id = payload.get("訂單編號")
        if not order_id:
            exceptions.append(ParsedException("missing_order_id", "缺少 Rezio 旅客訂單編號", row_number, payload, "error"))
            continue
        traveller_map.setdefault(order_id, []).append((row_number, payload))

    order_ids = sorted(set(sales_map) | set(traveller_map))
    orders: list[NormalizedOrder] = []
    for order_id in order_ids:
        sales_row_number, sales_row = sales_map.get(order_id, (None, None))
        traveller_rows_with_number = traveller_map.get(order_id, [])
        traveller_rows = [payload for _, payload in traveller_rows_with_number]
        seed_row = sales_row or (traveller_rows[0] if traveller_rows else None)
        if seed_row is None:
            continue

        product_name = first_non_empty(
            sales_row.get("行程名稱") if sales_row else None,
            seed_row.get("行程名稱"),
        )
        if not product_name:
            row_number = sales_row_number or traveller_rows_with_number[0][0]
            exceptions.append(ParsedException("missing_product_name", "缺少 Rezio 商品名稱", row_number, seed_row))
            continue

        customer_name = join_texts(
            sales_row.get("客戶姓") if sales_row else None,
            sales_row.get("客戶名") if sales_row else None,
            separator="",
        ) or join_texts(
            seed_row.get("客戶 - 姓"),
            seed_row.get("客戶 - 名"),
            separator="",
        )

        pax = len(traveller_rows) or extract_rezio_sales_pax(sales_row)
        status = normalize_status(
            first_non_empty(
                sales_row.get("訂單狀態") if sales_row else None,
                seed_row.get("狀態"),
            )
        )

        raw_payload = {
            "sales_row": sales_row,
            "traveller_rows": traveller_rows,
            "travellers": build_rezio_travellers(traveller_rows),
            "flight_info": build_rezio_flight_info(traveller_rows),
        }

        orders.append(
            NormalizedOrder(
                source_platform="Rezio",
                platform_order_id=order_id,
                supplier_order_id=first_non_empty(
                    sales_row.get("通路訂單編號") if sales_row else None,
                    seed_row.get("通路訂單編號"),
                ),
                customer_name=customer_name,
                phone=first_non_empty(
                    seed_row.get("客戶 - 手機號碼"),
                    seed_row.get("訂單資訊 - 手機號碼"),
                ),
                email=first_non_empty(
                    seed_row.get("客戶 - 電子郵件"),
                    seed_row.get("訂單資訊 - 電子郵件"),
                ),
                product_name=product_name,
                product_code=first_non_empty(
                    sales_row.get("行程代碼") if sales_row else None,
                    seed_row.get("行程代碼"),
                ),
                travel_date=parse_date(first_non_empty(
                    sales_row.get("出發時間(當地時間)") if sales_row else None,
                    seed_row.get("出發時間"),
                )),
                pax=pax or None,
                amount=parse_decimal(
                    first_non_empty(
                        sales_row.get("訂單總額") if sales_row else None,
                        sales_row.get("折扣後結帳總額") if sales_row else None,
                        sales_row.get("總售價(售價x數量)") if sales_row else None,
                    )
                ),
                currency=first_non_empty(
                    sales_row.get("訂單幣別") if sales_row else None,
                    sales_row.get("結帳幣別") if sales_row else None,
                    sales_row.get("行程幣別") if sales_row else None,
                ),
                status=status,
                booked_at=parse_datetime(first_non_empty(
                    sales_row.get("下訂時間(瀏覽器時間)") if sales_row else None,
                    seed_row.get("下訂時間"),
                )),
                remarks=join_texts(
                    sales_row.get("客戶備註") if sales_row else None,
                    sales_row.get("供應商註記") if sales_row else None,
                    seed_row.get("訂單資訊 - 抵達航班編號"),
                    seed_row.get("訂單資訊 - 出發航班編號"),
                ),
                raw_payload=raw_payload,
            )
        )

    return orders, exceptions


def load_records(
    file_path: Path,
    required_columns: list[str],
    sheet_keywords: list[str],
    *,
    allow_missing: bool = False,
) -> list[tuple[int, dict[str, str]]]:
    if file_path.suffix.lower() == ".csv":
        raw_df = pd.read_csv(file_path, dtype=str, header=None)
        return dataframe_to_records(raw_df, required_columns)

    workbook = load_excel_workbook(file_path)
    sheet_name, raw_df = select_sheet(workbook, required_columns, sheet_keywords)
    if raw_df is None:
        if allow_missing:
            return []
        raise ValueError(f"missing worksheet for columns: {required_columns}")
    return dataframe_to_records(raw_df, required_columns, sheet_name=sheet_name)


def load_excel_workbook(file_path: Path) -> dict[str, pd.DataFrame]:
    workbook = load_workbook(file_path, data_only=True)
    result: dict[str, pd.DataFrame] = {}
    for worksheet in workbook.worksheets:
        rows = [list(row) for row in worksheet.iter_rows(values_only=True)]
        result[worksheet.title] = pd.DataFrame(rows)
    return result


def select_sheet(
    workbook: dict[str, pd.DataFrame],
    required_columns: list[str],
    sheet_keywords: list[str],
) -> tuple[str | None, pd.DataFrame | None]:
    ranked_sheets: list[tuple[int, int, str, pd.DataFrame]] = []
    for index, (sheet_name, raw_df) in enumerate(workbook.items()):
        header_row_index = find_header_row_index(raw_df, required_columns)
        if header_row_index is None:
            continue
        keyword_score = sum(1 for keyword in sheet_keywords if keyword.lower() in sheet_name.lower())
        ranked_sheets.append((keyword_score, -index, sheet_name, raw_df))

    if not ranked_sheets:
        return None, None

    ranked_sheets.sort(reverse=True)
    _, _, sheet_name, raw_df = ranked_sheets[0]
    return sheet_name, raw_df


def dataframe_to_records(
    raw_df: pd.DataFrame,
    required_columns: list[str],
    *,
    sheet_name: str | None = None,
) -> list[tuple[int, dict[str, str]]]:
    header_row_index = find_header_row_index(raw_df, required_columns)
    if header_row_index is None:
        target = sheet_name or "file"
        raise ValueError(f"unable to detect header row in {target}")

    header_values = [to_text(value) for value in raw_df.iloc[header_row_index].tolist()]
    body_df = raw_df.iloc[header_row_index + 1 :].copy()
    body_df.columns = header_values
    body_df = body_df.loc[:, [column != "" for column in body_df.columns]]
    body_df = body_df.dropna(how="all")

    records: list[tuple[int, dict[str, str]]] = []
    for offset, (_, row) in enumerate(body_df.iterrows(), start=header_row_index + 2):
        payload = {str(key).strip(): to_text(value) for key, value in row.to_dict().items() if str(key).strip()}
        if any(value for value in payload.values()):
            records.append((offset, payload))
    return records


def find_header_row_index(raw_df: pd.DataFrame, required_columns: list[str]) -> int | None:
    normalized_targets = [normalize_key(column) for column in required_columns]
    best_index: int | None = None
    best_score = -1
    scan_rows = min(len(raw_df), 10)

    for index in range(scan_rows):
        row_values = [normalize_key(to_text(value)) for value in raw_df.iloc[index].tolist()]
        score = sum(1 for target in normalized_targets if target in row_values)
        if score > best_score:
            best_score = score
            best_index = index

    if best_score < max(2, min(len(required_columns), 3)):
        return None
    return best_index


def normalize_key(value: str) -> str:
    return re.sub(r"\s+", "", value).replace("_", "").lower()


def to_text(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    parsed = pd.to_datetime(clean_datetime_text(value), errors="coerce")
    if pd.isna(parsed):
        return None
    return parsed.date()


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = pd.to_datetime(clean_datetime_text(value), errors="coerce")
    if pd.isna(parsed):
        return None
    return parsed.to_pydatetime()


def parse_decimal(value: str | None) -> Decimal | None:
    if value in (None, ""):
        return None
    cleaned = re.sub(r"[^\d.\-]", "", str(value))
    if not cleaned:
        return None
    try:
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def first_int(value: str | None) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(float(str(value)))
    except ValueError:
        return None


def sum_ints(*values: str | None) -> int | None:
    parsed_values = [first_int(value) for value in values if first_int(value) is not None]
    if not parsed_values:
        return None
    return sum(parsed_values)


def first_non_empty(*values: str | None) -> str | None:
    for value in values:
        if value not in (None, ""):
            return str(value).strip()
    return None


def clean_datetime_text(value: str) -> str:
    cleaned = re.sub(r"\s*\(gmt[+-]?\d+\)\s*", "", str(value), flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"\s*\(utc\s*[+-]?\d+:\d+\)\s*", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(
        r"^(\d{4}-\d{2}-\d{2})\s+(AM|PM)\s+(\d{2}:\d{2}(?::\d{2})?)$",
        r"\1 \3 \2",
        cleaned,
        flags=re.IGNORECASE,
    )
    return cleaned


def join_texts(*values: str | None, separator: str = " | ") -> str | None:
    items = []
    for value in values:
        if value in (None, ""):
            continue
        text = str(value).strip()
        if text and text not in items:
            items.append(text)
    if not items:
        return None
    return separator.join(items)


def unique_values(values: list[str | None]) -> list[str]:
    result: list[str] = []
    for value in values:
        if value in (None, ""):
            continue
        if value not in result:
            result.append(value)
    return result


def normalize_status(status: str | None) -> str | None:
    if not status:
        return None
    raw = str(status).strip().lower()
    if "取消處理中" in status or "取消处理中" in status or "cancelling" in raw:
        return "cancelling"
    if "取消" in status or "cancel" in raw:
        return "cancelled"
    if "保留" in status or "pending" in raw or "待" in status:
        return "pending"
    if "改期" in status or "resched" in raw:
        return "rescheduled"
    if "處理" in status or "确认" in status or "確認" in status or "confirm" in raw:
        return "confirmed"
    return raw


def find_email_in_row(payload: dict[str, str]) -> str | None:
    for value in payload.values():
        if "@" in value:
            return value
    return None


def find_phone_in_row(payload: dict[str, str]) -> str | None:
    for key, value in payload.items():
        if any(token in key for token in ["手機", "电话", "電話", "mobile", "phone"]):
            if value:
                return value
    return None


def build_klook_travellers(group: list[dict[str, str]]) -> list[dict[str, str]]:
    travellers: list[dict[str, str]] = []
    for index, row in enumerate(group, start=1):
        travellers.append(
            {
                "index": str(index),
                "name": join_texts(row.get("10010002-姓氏"), row.get("10010003-名字"), separator=" "),
                "nationality": row.get("10010005-國家／地區"),
                "phone": first_non_empty(row.get("10010008-手機號碼"), find_phone_in_row(row)),
                "email": find_email_in_row(row),
            }
        )
    return travellers


def extract_rezio_sales_pax(payload: dict[str, str] | None) -> int:
    if not payload:
        return 0
    numeric_total = sum(
        first_int(payload.get(column)) or 0
        for column in ["數量(人)", "數量(團體)", "數量(項目)", "數量(加購項)"]
    )
    if numeric_total:
        return numeric_total

    option_text = payload.get("資源使用分配") or payload.get("套餐選項") or ""
    matches = re.findall(r"x\s*(\d+)", option_text, flags=re.IGNORECASE)
    if matches:
        return sum(int(match) for match in matches)
    return 0


def build_rezio_travellers(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    travellers: list[dict[str, str]] = []
    for row in rows:
        travellers.append(
            {
                "label": row.get("旅客") or "",
                "name": join_texts(row.get("姓"), row.get("名"), separator=" "),
                "passport_name": join_texts(row.get("護照英文姓"), row.get("護照英文名"), separator=" "),
                "nationality": row.get("國籍") or "",
                "phone": row.get("手機號碼") or "",
                "email": row.get("電子郵件") or "",
            }
        )
    return travellers


def build_rezio_flight_info(rows: list[dict[str, str]]) -> dict[str, Any]:
    arrival_airports = unique_values([row.get("訂單資訊 - 抵達機場") for row in rows])
    arrival_flights = unique_values([row.get("訂單資訊 - 抵達航班編號") for row in rows])
    departure_airports = unique_values([row.get("訂單資訊 - 出發機場") for row in rows])
    departure_flights = unique_values([row.get("訂單資訊 - 出發航班編號") for row in rows])
    return {
        "arrival_airports": arrival_airports,
        "arrival_flights": arrival_flights,
        "departure_airports": departure_airports,
        "departure_flights": departure_flights,
    }
