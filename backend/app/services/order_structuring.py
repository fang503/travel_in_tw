from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from app.services.parsers import NormalizedOrder

STRUCTURED_ORDER_FIELDS = [
    "channel_order_id",
    "cart_id",
    "customer_nationality",
    "package_name",
    "spec_1",
    "spec_2",
    "spec_3",
    "quantity",
    "adult_count",
    "child_count",
    "unit",
    "service_type",
    "service_direction",
    "airport_code",
    "airport_name",
    "flight_number",
    "arrival_date",
    "arrival_time",
    "departure_date",
    "departure_time",
    "contact_channel",
    "contact_value",
    "fulfillment_status",
    "visa_option",
    "visa_valid_from",
    "visa_submission_date",
    "visa_issuance_date",
    "source_file_name",
    "source_batch_id",
]

EMPTY_MARKERS = {"", "-", "--", "—", "nan", "none", "null", "nil", "n/a", "na"}


@dataclass
class StructuredOrderData:
    order_fields: dict[str, Any]
    travelers: list[dict[str, Any]]
    flights: list[dict[str, Any]]
    fulfillment: dict[str, Any] | None


def extract_structured_order_data(order: NormalizedOrder) -> StructuredOrderData:
    platform = (order.source_platform or "").lower()
    if platform == "kkday":
        data = build_kkday_structure(order)
    elif platform == "klook":
        data = build_klook_structure(order)
    elif platform == "rezio":
        data = build_rezio_structure(order)
    else:
        data = StructuredOrderData(build_blank_order_fields(order), [], [], None)

    hydrate_order_fields_from_children(data.order_fields, data.flights, data.fulfillment)
    data.travelers = dedupe_records(data.travelers)
    data.flights = dedupe_records(data.flights)
    return data


def build_blank_order_fields(order: NormalizedOrder) -> dict[str, Any]:
    fields = {field_name: None for field_name in STRUCTURED_ORDER_FIELDS}
    fields["source_file_name"] = clean_text(order.raw_payload.get("source_file_name")) if order.raw_payload else None
    fields["source_batch_id"] = to_int(order.raw_payload.get("source_batch_id")) if order.raw_payload else None
    fields["fulfillment_status"] = clean_text(order.status)
    return fields


def build_kkday_structure(order: NormalizedOrder) -> StructuredOrderData:
    raw = order.raw_payload or {}
    package_name = clean_text(raw.get("套餐名稱"))
    spec_1 = clean_text(raw.get("規格一"))
    spec_2 = clean_text(raw.get("規格二"))
    spec_3 = clean_text(raw.get("規格三"))
    service_type = infer_service_type(order.product_name, package_name, spec_1, spec_2, spec_3)
    service_direction = infer_service_direction(package_name, spec_1, spec_2, spec_3)
    airport_source = pick_first(spec_1, spec_2, spec_3, package_name, order.product_name)
    contact_value = pick_first(order.email, order.phone)
    contact_channel = infer_contact_channel(contact_value)
    fields = build_blank_order_fields(order)
    fields.update(
        {
            "package_name": package_name,
            "spec_1": spec_1,
            "spec_2": spec_2,
            "spec_3": spec_3,
            "quantity": to_int(raw.get("數量")) or order.pax,
            "adult_count": to_int(raw.get("成人")),
            "child_count": to_int(raw.get("兒童")),
            "unit": clean_text(raw.get("單位")),
            "customer_nationality": clean_text(raw.get("訂購人國籍")),
            "service_type": service_type,
            "service_direction": service_direction,
            "airport_code": extract_airport_code(airport_source),
            "airport_name": extract_airport_name(airport_source),
            "contact_channel": contact_channel,
            "contact_value": contact_value,
            "visa_option": build_visa_option(service_type, package_name, spec_1, spec_2, spec_3),
            "visa_valid_from": order.travel_date if service_type == "visa" else None,
        }
    )

    travelers = [
        traveler_record(
            sequence_no=1,
            traveler_label="旅客1",
            full_name=order.customer_name,
            nationality=clean_text(raw.get("訂購人國籍")),
            phone=order.phone,
            email=order.email,
        )
    ]
    fulfillment = fulfillment_record(
        service_type=service_type,
        service_direction=service_direction,
        airport_code=fields["airport_code"],
        airport_name=fields["airport_name"],
        status=order.status,
        contact_channel=contact_channel,
        contact_value=contact_value,
        visa_option=fields["visa_option"],
        visa_valid_from=fields["visa_valid_from"],
        pax=order.pax,
        notes=order.remarks,
    )
    return StructuredOrderData(fields, compact_records(travelers), [], fulfillment)


def build_klook_structure(order: NormalizedOrder) -> StructuredOrderData:
    raw = order.raw_payload or {}
    primary_row = raw.get("primary_row") or {}
    merged_rows = raw.get("merged_rows") or []
    rows = [primary_row, *merged_rows]
    package_name = clean_text(primary_row.get("方案名稱"))
    service_type = infer_service_type(order.product_name, package_name)
    service_direction = infer_service_direction(package_name, order.product_name)
    airport_code = extract_airport_code(package_name)
    airport_name = extract_airport_name(package_name)
    contact_value = first_non_empty_contact(rows) or pick_first(order.email, order.phone)
    contact_channel = infer_contact_channel(contact_value)
    adult_count, child_count = count_klook_passengers(rows)
    flights = build_klook_flights(rows, package_name)
    travelers = build_klook_travelers(rows)
    fields = build_blank_order_fields(order)
    fields.update(
        {
            "package_name": package_name,
            "quantity": order.pax or to_int(primary_row.get("預訂天數")),
            "adult_count": adult_count,
            "child_count": child_count,
            "unit": clean_text(primary_row.get("單位")),
            "customer_nationality": pick_first(
                clean_text(primary_row.get("10010005-國家／地區")),
                first_truthy_value(travelers, "nationality"),
            ),
            "service_type": service_type,
            "service_direction": service_direction,
            "airport_code": airport_code,
            "airport_name": airport_name,
            "contact_channel": contact_channel,
            "contact_value": contact_value,
            "flight_number": first_truthy_value(flights, "flight_number"),
        }
    )
    fulfillment = fulfillment_record(
        service_type=service_type,
        service_direction=service_direction,
        airport_code=airport_code,
        airport_name=airport_name,
        status=order.status,
        contact_channel=contact_channel,
        contact_value=contact_value,
        pax=order.pax,
        notes=order.remarks,
    )
    return StructuredOrderData(fields, travelers, flights, fulfillment)


def build_rezio_structure(order: NormalizedOrder) -> StructuredOrderData:
    raw = order.raw_payload or {}
    sales_row = raw.get("sales_row") or {}
    traveller_rows = raw.get("traveller_rows") or []
    package_name = pick_first(
        clean_text(sales_row.get("套餐選項")),
        clean_text(traveller_rows[0].get("套餐選項")) if traveller_rows else None,
    )
    service_type = infer_service_type(order.product_name, package_name)
    service_direction = infer_service_direction(package_name, order.product_name)
    travelers = build_rezio_travelers(traveller_rows)
    flights = build_rezio_flights(traveller_rows)
    contact_value = pick_first(
        first_truthy_value(flights, "contact_value"),
        first_truthy_value(travelers, "email"),
        first_truthy_value(travelers, "phone"),
        order.email,
        order.phone,
    )
    contact_channel = infer_contact_channel(contact_value)
    fields = build_blank_order_fields(order)
    fields.update(
        {
            "channel_order_id": clean_text(sales_row.get("通路訂單編號")),
            "cart_id": clean_text(sales_row.get("購物車編號")),
            "package_name": package_name,
            "quantity": order.pax,
            "customer_nationality": pick_first(
                clean_text(traveller_rows[0].get("客戶 - 國家/地區")) if traveller_rows else None,
                first_truthy_value(travelers, "nationality"),
            ),
            "service_type": service_type,
            "service_direction": service_direction,
            "airport_code": pick_first(first_truthy_value(flights, "airport_code"), extract_airport_code(package_name)),
            "airport_name": pick_first(first_truthy_value(flights, "airport_name"), extract_airport_name(package_name)),
            "contact_channel": contact_channel,
            "contact_value": contact_value,
            "flight_number": first_truthy_value(flights, "flight_number"),
            "visa_option": build_visa_option(service_type, package_name),
            "visa_valid_from": order.travel_date if service_type == "visa" else None,
        }
    )
    fulfillment = fulfillment_record(
        service_type=service_type,
        service_direction=service_direction,
        airport_code=fields["airport_code"],
        airport_name=fields["airport_name"],
        status=order.status,
        contact_channel=contact_channel,
        contact_value=contact_value,
        visa_option=fields["visa_option"],
        visa_valid_from=fields["visa_valid_from"],
        pax=order.pax,
        notes=order.remarks,
    )
    return StructuredOrderData(fields, travelers, flights, fulfillment)


def hydrate_order_fields_from_children(
    fields: dict[str, Any],
    flights: list[dict[str, Any]],
    fulfillment: dict[str, Any] | None,
) -> None:
    arrival_flight = next((item for item in flights if item.get("segment_type") == "arrival"), None)
    departure_flight = next((item for item in flights if item.get("segment_type") == "departure"), None)
    primary_flight = arrival_flight or departure_flight or (flights[0] if flights else None)

    if primary_flight:
        fields["flight_number"] = pick_first(fields.get("flight_number"), primary_flight.get("flight_number"))
        fields["airport_code"] = pick_first(fields.get("airport_code"), primary_flight.get("airport_code"))
        fields["airport_name"] = pick_first(fields.get("airport_name"), primary_flight.get("airport_name"))
        fields["contact_channel"] = pick_first(fields.get("contact_channel"), primary_flight.get("contact_channel"))
        fields["contact_value"] = pick_first(fields.get("contact_value"), primary_flight.get("contact_value"))

    if arrival_flight:
        fields["arrival_date"] = pick_first(fields.get("arrival_date"), arrival_flight.get("flight_date"))
        fields["arrival_time"] = pick_first(fields.get("arrival_time"), arrival_flight.get("flight_time"))

    if departure_flight:
        fields["departure_date"] = pick_first(fields.get("departure_date"), departure_flight.get("flight_date"))
        fields["departure_time"] = pick_first(fields.get("departure_time"), departure_flight.get("flight_time"))

    if fulfillment:
        fields["service_type"] = pick_first(fields.get("service_type"), fulfillment.get("service_type"))
        fields["service_direction"] = pick_first(fields.get("service_direction"), fulfillment.get("service_direction"))
        fields["airport_code"] = pick_first(fields.get("airport_code"), fulfillment.get("airport_code"))
        fields["airport_name"] = pick_first(fields.get("airport_name"), fulfillment.get("airport_name"))
        fields["contact_channel"] = pick_first(fields.get("contact_channel"), fulfillment.get("contact_channel"))
        fields["contact_value"] = pick_first(fields.get("contact_value"), fulfillment.get("contact_value"))
        fields["fulfillment_status"] = pick_first(fields.get("fulfillment_status"), fulfillment.get("status"))
        fields["visa_option"] = pick_first(fields.get("visa_option"), fulfillment.get("visa_option"))
        fields["visa_valid_from"] = pick_first(fields.get("visa_valid_from"), fulfillment.get("visa_valid_from"))
        fields["visa_submission_date"] = pick_first(fields.get("visa_submission_date"), fulfillment.get("submission_date"))
        fields["visa_issuance_date"] = pick_first(fields.get("visa_issuance_date"), fulfillment.get("issuance_date"))


def build_klook_travelers(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    travelers: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        first_name = clean_text(row.get("10010003-名字"))
        last_name = clean_text(row.get("10010002-姓氏"))
        gender = find_row_value(row, "性別")
        travelers.append(
            traveler_record(
                sequence_no=index,
                traveler_label=f"旅客{index}",
                full_name=join_name(last_name, first_name),
                first_name=first_name,
                last_name=last_name,
                nationality=clean_text(row.get("10010005-國家／地區")),
                gender=gender,
                passport_expiry_date=parse_date_value(find_row_value(row, "護照效期")),
                phone=pick_first(clean_text(row.get("10010008-手機號碼")), find_row_value(row, "聯繫電話號碼")),
                email=find_email_in_values(row.values()),
            )
        )
    return compact_records(travelers)


def build_rezio_travelers(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    travelers: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        first_name = clean_text(row.get("名"))
        last_name = clean_text(row.get("姓"))
        passport_first_name = clean_text(row.get("護照英文名"))
        passport_last_name = clean_text(row.get("護照英文姓"))
        travelers.append(
            traveler_record(
                sequence_no=index,
                traveler_label=clean_text(row.get("旅客")) or f"旅客{index}",
                full_name=join_name(last_name, first_name),
                first_name=first_name,
                last_name=last_name,
                passport_first_name=passport_first_name,
                passport_last_name=passport_last_name,
                passport_name=join_name(passport_last_name, passport_first_name),
                nationality=clean_text(row.get("國籍")),
                gender=clean_text(row.get("客戶 - 性別")),
                phone=pick_first(clean_text(row.get("手機號碼")), clean_text(row.get("客戶 - 手機號碼"))),
                email=pick_first(clean_text(row.get("電子郵件")), clean_text(row.get("客戶 - 電子郵件"))),
            )
        )
    return compact_records(travelers)


def build_klook_flights(rows: list[dict[str, Any]], package_name: str | None) -> list[dict[str, Any]]:
    flights: list[dict[str, Any]] = []
    base_airport_code = extract_airport_code(package_name)
    base_airport_name = extract_airport_name(package_name)
    base_direction = infer_service_direction(package_name)

    for row in rows:
        for segment_type in available_klook_segments(row, base_direction):
            flight = make_klook_flight(row, segment_type, base_airport_code, base_airport_name)
            if flight:
                flights.append(flight)

    return compact_records(flights)


def make_klook_flight(
    row: dict[str, Any],
    segment_type: str,
    base_airport_code: str | None,
    base_airport_name: str | None,
) -> dict[str, Any] | None:
    if segment_type == "arrival":
        flight_date = parse_date_value(find_row_value_by_tokens(row, "抵達日期", "入境日期"))
        flight_time = find_row_value_by_tokens(row, "抵達時間")
        flight_number = find_row_value_by_tokens(row, "航班編號", "航班代號", preferred_tokens=["抵達", "入境"])
        notes = find_row_value_by_tokens(row, "備註", preferred_tokens=["抵達", "入境"])
        contact_value = find_row_value_by_tokens(row, "通訊軟體", preferred_tokens=["抵達", "入境"])
    else:
        flight_date = parse_date_value(find_row_value_by_tokens(row, "起飛日期", "出境日期", "出發日期"))
        flight_time = find_row_value_by_tokens(row, "起飛時間", "出發時間", "航班時間")
        flight_number = find_row_value_by_tokens(row, "航班編號", "航班代號", preferred_tokens=["起飛", "出境", "出發"])
        notes = find_row_value_by_tokens(row, "備註", preferred_tokens=["起飛", "出境", "出發"])
        contact_value = find_row_value_by_tokens(row, "通訊軟體", preferred_tokens=["起飛", "出境", "出發"])

    if not any([segment_type, flight_date, flight_time, flight_number, contact_value, notes]):
        return None

    return flight_record(
        segment_type=segment_type,
        airport_code=base_airport_code,
        airport_name=base_airport_name,
        flight_number=flight_number,
        flight_date=flight_date,
        flight_time=flight_time,
        contact_channel=infer_contact_channel(contact_value),
        contact_value=contact_value,
        notes=notes,
    )


def build_rezio_flights(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flights: list[dict[str, Any]] = []
    for row in rows:
        arrival_text = clean_text(row.get("訂單資訊 - 抵達日期和時間")) or clean_text(row.get("抵達日期和時間"))
        departure_text = clean_text(row.get("訂單資訊 - 出發日期和時間"))
        contact_value = pick_first(
            clean_text(row.get("訂單資訊 - 電子郵件")),
            clean_text(row.get("訂單資訊 - 手機號碼")),
            clean_text(row.get("客戶 - 電子郵件")),
            clean_text(row.get("客戶 - 手機號碼")),
        )
        arrival_airport = clean_text(row.get("訂單資訊 - 抵達機場")) or clean_text(row.get("抵達機場"))
        departure_airport = clean_text(row.get("訂單資訊 - 出發機場"))

        arrival_flight = flight_record(
            segment_type="arrival",
            airport_code=extract_airport_code(arrival_airport),
            airport_name=extract_airport_name(arrival_airport),
            flight_number=clean_text(row.get("訂單資訊 - 抵達航班編號")),
            flight_date=parse_date_value(arrival_text),
            flight_time=parse_time_value(arrival_text),
            contact_channel=infer_contact_channel(contact_value),
            contact_value=contact_value,
        )
        departure_flight = flight_record(
            segment_type="departure",
            airport_code=extract_airport_code(departure_airport),
            airport_name=extract_airport_name(departure_airport),
            flight_number=clean_text(row.get("訂單資訊 - 出發航班編號")),
            flight_date=parse_date_value(departure_text),
            flight_time=parse_time_value(departure_text),
            contact_channel=infer_contact_channel(contact_value),
            contact_value=contact_value,
        )
        if is_meaningful_record(arrival_flight):
            flights.append(arrival_flight)
        if is_meaningful_record(departure_flight):
            flights.append(departure_flight)

    return compact_records(flights)


def fulfillment_record(**values: Any) -> dict[str, Any] | None:
    cleaned = {key: normalize_scalar(value) for key, value in values.items()}
    return cleaned if any(value is not None for value in cleaned.values()) else None


def traveler_record(**values: Any) -> dict[str, Any]:
    return {key: normalize_scalar(value) for key, value in values.items()}


def flight_record(**values: Any) -> dict[str, Any]:
    return {key: normalize_scalar(value) for key, value in values.items()}


def compact_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [record for record in records if is_meaningful_record(record)]


def dedupe_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    unique: list[dict[str, Any]] = []
    seen: set[tuple[tuple[str, str], ...]] = set()
    for record in records:
        normalized_items = tuple(sorted((key, normalize_hash_value(value)) for key, value in record.items()))
        if normalized_items in seen:
            continue
        seen.add(normalized_items)
        unique.append(record)
    return unique


def is_meaningful_record(record: dict[str, Any] | None) -> bool:
    if not record:
        return False
    return any(value not in (None, "", []) for value in record.values())


def first_non_empty_contact(rows: list[dict[str, Any]]) -> str | None:
    for row in rows:
        for key, value in row.items():
            label = str(key)
            text = clean_text(value)
            if not text:
                continue
            if "通訊軟體" in label:
                return text
    for row in rows:
        for key, value in row.items():
            label = str(key)
            text = clean_text(value)
            if not text:
                continue
            if "@" in text:
                return text
            if "手機號碼" in label or "聯繫電話號碼" in label:
                return text
    return None


def count_klook_passengers(rows: list[dict[str, Any]]) -> tuple[int | None, int | None]:
    adult_count = 0
    child_count = 0
    for row in rows:
        unit = clean_text(row.get("單位"))
        if not unit:
            continue
        lowered = unit.lower()
        if "兒童" in unit or "child" in lowered:
            child_count += 1
        else:
            adult_count += 1
    return (adult_count or None, child_count or None)


def first_truthy_value(records: list[dict[str, Any]], field_name: str) -> Any:
    for record in records:
        value = record.get(field_name)
        if value not in (None, ""):
            return value
    return None


def build_visa_option(service_type: str | None, *candidates: Any) -> str | None:
    if service_type != "visa":
        return None
    return join_texts(*candidates)


def infer_service_type(*candidates: Any) -> str | None:
    text = " ".join(item for item in (clean_text(candidate) for candidate in candidates) if item).lower()
    if not text:
        return None
    if "簽證" in text or "visa" in text:
        return "visa"
    if "vip" in text and ("通關" in text or "fast track" in text):
        return "vip_fast_track"
    if "優先通關" in text or "快速通關" in text or "fast track" in text or "通關" in text:
        return "fast_track"
    return None


def infer_service_direction(*candidates: Any) -> str | None:
    text = " ".join(item for item in (clean_text(candidate) for candidate in candidates) if item).lower()
    if not text:
        return None
    if any(token in text for token in ["入境", "進入越南", "arrival", "arrive"]):
        return "arrival"
    if any(token in text for token in ["出境", "離開越南", "departure", "depart", "出發"]):
        return "departure"
    return None


def infer_contact_channel(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    lowered = text.lower()
    if "line" in lowered:
        return "line"
    if "whatsapp" in lowered:
        return "whatsapp"
    if "wechat" in lowered or "we chat" in lowered:
        return "wechat"
    if "@" in text:
        return "email"
    if re.search(r"\d", text):
        return "phone"
    return "other"


def extract_airport_code(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    bracket_match = re.search(r"[\(（]([A-Z]{3})[\)）]", text)
    if bracket_match:
        return bracket_match.group(1)
    exact_match = re.fullmatch(r"[A-Z]{3}", text)
    if exact_match:
        return text
    loose_match = re.search(r"\b([A-Z]{3})\b", text)
    if loose_match:
        return loose_match.group(1)
    return None


def extract_airport_name(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    if re.fullmatch(r"[A-Z]{3}", text):
        return None
    cleaned = re.sub(r"^[^：:]*[：:]\s*", "", text)
    cleaned = re.sub(r"[\(（][A-Z]{3}[\)）]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -|·")
    return cleaned or None


def find_group_value(group: dict[str, str], *tokens: str) -> str | None:
    for key, value in group.items():
        if all(token not in key for token in tokens):
            continue
        text = clean_text(value)
        if text:
            return text
    return None


def available_klook_segments(row: dict[str, Any], base_direction: str | None) -> list[str]:
    segments: list[str] = []
    if find_row_value_by_tokens(row, "抵達日期", "入境日期", "抵達時間", "抵達航班", "入境"):
        segments.append("arrival")
    if find_row_value_by_tokens(row, "起飛日期", "出境日期", "出發日期", "起飛時間", "出發時間", "出境"):
        segments.append("departure")
    if not segments and base_direction:
        segments.append(base_direction)
    return segments


def find_row_value(row: dict[str, Any], token: str) -> str | None:
    for key, value in row.items():
        if token not in str(key):
            continue
        text = clean_text(value)
        if text:
            return text
    return None


def find_row_value_by_tokens(
    row: dict[str, Any],
    *tokens: str,
    preferred_tokens: list[str] | None = None,
) -> str | None:
    preferred_tokens = preferred_tokens or []
    for key, value in row.items():
        label = str(key)
        if not any(token in label for token in tokens):
            continue
        if preferred_tokens and not any(token in label for token in preferred_tokens):
            continue
        text = clean_text(value)
        if text:
            return text
    if preferred_tokens:
        return find_row_value_by_tokens(row, *tokens)
    return None


def find_email_in_values(values: Any) -> str | None:
    for value in values:
        text = clean_text(value)
        if text and "@" in text:
            return text
    return None


def pick_first(*values: Any) -> Any:
    for value in values:
        normalized = normalize_scalar(value)
        if normalized is not None:
            return normalized
    return None


def join_name(last_name: Any, first_name: Any) -> str | None:
    parts = [clean_text(last_name), clean_text(first_name)]
    parts = [part for part in parts if part]
    if not parts:
        return None
    return " ".join(parts)


def join_texts(*values: Any) -> str | None:
    parts: list[str] = []
    for value in values:
        text = clean_text(value)
        if text and text not in parts:
            parts.append(text)
    return " | ".join(parts) if parts else None


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if text.lower() in EMPTY_MARKERS:
        return None
    return text


def normalize_scalar(value: Any) -> Any:
    if isinstance(value, str):
        return clean_text(value)
    return value


def normalize_hash_value(value: Any) -> str:
    if isinstance(value, date):
        return value.isoformat()
    return "" if value is None else str(value)


def parse_date_value(value: Any) -> date | None:
    text = clean_text(value)
    if not text:
        return None
    match = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def parse_time_value(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    match = re.search(r"(\d{2}:\d{2}(?::\d{2})?)", text)
    return match.group(1) if match else None


def to_int(value: Any) -> int | None:
    text = clean_text(value)
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        return None
