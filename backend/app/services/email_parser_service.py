from __future__ import annotations

import json
import re
import inspect
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.email_message import EmailMessage
from app.models.email_event import EmailEvent
from app.services.ai_preprocess_settings_service import (
    AIImportRuntimeConfig,
    get_effective_ai_runtime_config,
    normalize_ai_provider,
    resolve_ai_base_url,
)
from app.services.ai_usage_service import (
    AI_FEATURE_EMAIL_PARSE,
    create_ai_operation_id,
    record_ai_completion,
    update_ai_usage_acceptance,
)

logger = get_logger(__name__)

KKDAY_PATTERNS = {
    "order_id": [
        re.compile(r"訂單編號\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"Order\s*(?:ID|Number|No\.?)\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"訂單號\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
    ],
    "cancellation": [
        re.compile(r"取消", re.IGNORECASE),
        re.compile(r"cancel", re.IGNORECASE),
    ],
    "reschedule": [
        re.compile(r"改期", re.IGNORECASE),
        re.compile(r"更改.*日期", re.IGNORECASE),
        re.compile(r"reschedule", re.IGNORECASE),
        re.compile(r"modif", re.IGNORECASE),
    ],
    "supplement": [
        re.compile(r"補充", re.IGNORECASE),
        re.compile(r"附加", re.IGNORECASE),
        re.compile(r"supplement", re.IGNORECASE),
    ],
}

KLOOK_PATTERNS = {
    "order_id": [
        re.compile(r"Booking\s*ID\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"訂單編號\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"Order\s*(?:ID|Number|No\.?)\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
    ],
    "cancellation": [
        re.compile(r"Cancellation", re.IGNORECASE),
        re.compile(r"取消", re.IGNORECASE),
    ],
    "reschedule": [
        re.compile(r"Modification", re.IGNORECASE),
        re.compile(r"改期", re.IGNORECASE),
        re.compile(r"reschedule", re.IGNORECASE),
    ],
    "supplement": [
        re.compile(r"Additional\s*Info", re.IGNORECASE),
        re.compile(r"補充", re.IGNORECASE),
    ],
}

REZIO_PATTERNS = {
    "order_id": [
        re.compile(r"訂單編號\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"订单编号\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"Order\s*(?:ID|Number|No\.?)\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"Booking\s*(?:ID|Number|No\.?)\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
        re.compile(r"通路訂單編號\s*[：:]\s*([A-Za-z0-9\-_]+)", re.IGNORECASE),
    ],
    "cancellation": [
        re.compile(r"取消", re.IGNORECASE),
        re.compile(r"cancel", re.IGNORECASE),
    ],
    "reschedule": [
        re.compile(r"改期", re.IGNORECASE),
        re.compile(r"更改.*(?:日期|時間|时间)", re.IGNORECASE),
        re.compile(r"reschedule", re.IGNORECASE),
        re.compile(r"modif", re.IGNORECASE),
    ],
    "supplement": [
        re.compile(r"補充", re.IGNORECASE),
        re.compile(r"补充", re.IGNORECASE),
        re.compile(r"旅客資訊", re.IGNORECASE),
        re.compile(r"旅客信息", re.IGNORECASE),
        re.compile(r"Additional\s*Info", re.IGNORECASE),
    ],
}

DATE_PATTERNS = [
    re.compile(
        r"(?:新(?:出發|出发|使用|旅行|旅遊|旅游)?日期|改期(?:至|为|為)?|更改(?:至|为|為)?|出發日期|出发日期|使用日期|Travel\s*Date|New\s*Date)\s*[：:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})",
        re.IGNORECASE,
    ),
    re.compile(r"(?:更改|修改|變更|变更)(?:日期|時間|时间)\s*[：:\-]?\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})", re.IGNORECASE),
    re.compile(r"(\d{4}[/-]\d{1,2}[/-]\d{1,2})\s*(?:出發|出发|使用|travel|departure)", re.IGNORECASE),
]
PAX_PATTERNS = [
    re.compile(r"(?:人數|人数|旅客數|旅客数|數量|数量|PAX|Passengers?)\s*[：:\-]?\s*(\d+)", re.IGNORECASE),
]
FLIGHT_PATTERNS = [
    re.compile(r"(?:航班(?:編號|编号|號|号)?|Flight(?:\s*No\.?)?)\s*[：:\-]?\s*([A-Z0-9]{2,4}\s?\d{2,5})", re.IGNORECASE),
]
PRODUCT_PATTERNS = [
    re.compile(r"(?:商品名稱|商品名称|產品名稱|产品名称|活動名稱|活动名称|Product|Activity)\s*[：:\-]?\s*(.+)", re.IGNORECASE),
]
REMARK_PATTERNS = [
    re.compile(r"(?:備註|备注|補充資料|补充资料|Additional\s*Info|Remark|Note)\s*[：:\-]?\s*(.+)", re.IGNORECASE),
]


@dataclass
class ParsedEmailInfo:
    platform: str | None
    order_id: str | None
    event_type: str
    changes: dict[str, Any]
    confidence: Decimal
    summary: str


def extract_order_info_by_rules(
    platform: str | None,
    subject: str,
    body: str,
) -> ParsedEmailInfo:
    text = f"{subject}\n{body}"
    if platform == "kkday":
        patterns = KKDAY_PATTERNS
    elif platform == "klook":
        patterns = KLOOK_PATTERNS
    elif platform == "rezio":
        patterns = REZIO_PATTERNS
    else:
        patterns = merge_platform_patterns(KKDAY_PATTERNS, KLOOK_PATTERNS, REZIO_PATTERNS)
    order_id = None
    for pattern in patterns.get("order_id", []):
        match = pattern.search(text)
        if match:
            order_id = match.group(1)
            break
    event_type = "other"
    for pattern in patterns.get("cancellation", []):
        if pattern.search(text):
            event_type = "cancellation"
            break
    if event_type == "other":
        for pattern in patterns.get("reschedule", []):
            if pattern.search(text):
                event_type = "order_change"
                break
    if event_type == "other":
        for pattern in patterns.get("supplement", []):
            if pattern.search(text):
                event_type = "supplement"
                break
    changes = extract_common_changes(text, event_type)
    confidence = Decimal("0.80") if order_id else Decimal("0.40")
    if platform and order_id:
        confidence = Decimal("0.90")
    elif platform or order_id:
        confidence = Decimal("0.65")
    if event_type == "order_change" and not changes:
        confidence = min(confidence, Decimal("0.70"))
    summary_parts = []
    if platform:
        summary_parts.append(f"[{platform.upper()}]")
    if order_id:
        summary_parts.append(f"订单 {order_id}")
    summary_parts.append(event_type)
    summary = " ".join(summary_parts)
    return ParsedEmailInfo(
        platform=platform,
        order_id=order_id,
        event_type=event_type,
        changes=changes,
        confidence=confidence,
        summary=summary,
    )


def merge_platform_patterns(*platform_patterns: dict[str, list[re.Pattern[str]]]) -> dict[str, list[re.Pattern[str]]]:
    merged: dict[str, list[re.Pattern[str]]] = {}
    for item in platform_patterns:
        for key, patterns in item.items():
            merged.setdefault(key, []).extend(patterns)
    return merged


def extract_common_changes(text: str, event_type: str) -> dict[str, Any]:
    changes: dict[str, Any] = {}
    if event_type == "cancellation":
        changes["status"] = "cancelled"
        return changes
    if event_type == "order_change":
        travel_date = extract_first_date(text)
        if travel_date:
            changes["travel_date"] = travel_date.isoformat()
            changes["status"] = "rescheduled"
    pax = extract_first_int(text, PAX_PATTERNS)
    if pax is not None:
        changes["pax"] = pax
    flight_number = extract_first_text(text, FLIGHT_PATTERNS)
    if flight_number:
        changes["flight_number"] = flight_number.replace(" ", "").upper()
    product_name = extract_first_line_text(text, PRODUCT_PATTERNS)
    if product_name:
        changes["product_name"] = product_name
    remarks = extract_first_line_text(text, REMARK_PATTERNS)
    if remarks:
        changes["remarks"] = remarks
    return changes


def extract_first_date(text: str) -> date | None:
    for pattern in DATE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        raw = match.group(1).replace("/", "-")
        parts = raw.split("-")
        if len(parts) != 3:
            continue
        try:
            return date(int(parts[0]), int(parts[1]), int(parts[2]))
        except ValueError:
            continue
    return None


def extract_first_int(text: str, patterns: list[re.Pattern[str]]) -> int | None:
    raw = extract_first_text(text, patterns)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def extract_first_text(text: str, patterns: list[re.Pattern[str]]) -> str | None:
    for pattern in patterns:
        match = pattern.search(text)
        if match:
            return match.group(1).strip()
    return None


def extract_first_line_text(text: str, patterns: list[re.Pattern[str]]) -> str | None:
    value = extract_first_text(text, patterns)
    if not value:
        return None
    return value.splitlines()[0].strip(" 　;；,，。")[:255] or None


def extract_order_info_by_ai_raw(
    platform: str | None,
    subject: str,
    body: str,
    runtime_config: AIImportRuntimeConfig,
    operation_id: str | None = None,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
) -> ParsedEmailInfo:
    try:
        from openai import OpenAI
    except ImportError:
        raise ValueError("未安装 openai SDK，无法使用 AI 邮件解析")
    provider = normalize_ai_provider(runtime_config.provider)
    base_url = resolve_ai_base_url(provider, runtime_config.base_url)
    if provider != "openai" and not base_url:
        raise ValueError(f"当前 AI 邮件解析提供方缺少 OpenAI 兼容 Base URL：{runtime_config.provider}")
    if not runtime_config.api_key:
        raise ValueError("AI 预处理已启用，但未配置 API Key")
    skill_path = Path(__file__).resolve().parents[1] / "skills" / "email_parse_openai_skill.md"
    skill_prompt = skill_path.read_text(encoding="utf-8")
    client = OpenAI(
        api_key=runtime_config.api_key,
        base_url=base_url if provider != "openai" or runtime_config.base_url else None,
        timeout=runtime_config.timeout_seconds,
    )
    user_payload = {
        "platform": platform or "unknown",
        "subject": subject[:500],
        "body": body[:3000],
    }
    completion = record_ai_completion(
        lambda: client.chat.completions.create(
            model=runtime_config.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "developer", "content": skill_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
        ),
        feature=AI_FEATURE_EMAIL_PARSE,
        provider=runtime_config.provider,
        model=runtime_config.model,
        operation_id=operation_id,
        attempt=1,
        request_ref_type=request_ref_type,
        request_ref_id=request_ref_id,
        input_summary=f"platform={platform or 'unknown'}, subject_length={len(subject)}, body_length={len(body)}",
    )
    content = completion.choices[0].message.content if completion.choices else None
    if not content:
        raise ValueError("AI 邮件解析未返回可用结果")
    payload = json.loads(content)
    return ParsedEmailInfo(
        platform=payload.get("platform") or platform,
        order_id=payload.get("order_id"),
        event_type=payload.get("event_type", "other"),
        changes=payload.get("changes", {}),
        confidence=Decimal(str(payload.get("confidence", "0.50"))),
        summary=payload.get("summary", ""),
    )


def extract_order_info_by_ai(
    platform: str | None,
    subject: str,
    body: str,
    runtime_config: AIImportRuntimeConfig,
    operation_id: str | None = None,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
) -> ParsedEmailInfo:
    resolved_operation_id = operation_id or create_ai_operation_id()
    try:
        return extract_order_info_by_ai_raw(
            platform,
            subject,
            body,
            runtime_config,
            operation_id=resolved_operation_id,
            request_ref_type=request_ref_type,
            request_ref_id=request_ref_id,
        )
    except Exception as exc:
        update_ai_usage_acceptance(
            resolved_operation_id,
            attempt=1,
            is_accepted=False,
            output_summary=f"AI output rejected by system parser: {exc}",
        )
        raise


def request_email_ai_parse(
    platform: str | None,
    subject: str,
    body: str,
    runtime_config: AIImportRuntimeConfig,
    *,
    operation_id: str,
    request_ref_type: str,
    request_ref_id: str | int,
) -> ParsedEmailInfo:
    parameters = inspect.signature(extract_order_info_by_ai).parameters
    supports_kwargs = any(parameter.kind == inspect.Parameter.VAR_KEYWORD for parameter in parameters.values())
    if supports_kwargs or "request_ref_id" in parameters:
        return extract_order_info_by_ai(
            platform,
            subject,
            body,
            runtime_config,
            operation_id=operation_id,
            request_ref_type=request_ref_type,
            request_ref_id=request_ref_id,
        )
    return extract_order_info_by_ai(platform, subject, body, runtime_config)


def parse_email_message(db: Session, message_id: int) -> EmailEvent | None:
    claimed = db.execute(
        update(EmailMessage)
        .where(
            EmailMessage.id == message_id,
            EmailMessage.processing_status == "pending",
        )
        .values(processing_status="processing")
    ).rowcount
    db.commit()
    if not claimed:
        return None

    msg = db.query(EmailMessage).filter(EmailMessage.id == message_id).first()
    if msg is None:
        return None
    try:
        platform = msg.source_platform
        body = msg.body_text or ""
        subject = msg.subject or ""
        rules_parsed = extract_order_info_by_rules(platform, subject, body)
        parsed = rules_parsed
        runtime_config = get_effective_ai_runtime_config(db)
        if runtime_config.email_enabled and runtime_config.api_key:
            ai_operation_id = create_ai_operation_id()
            try:
                ai_parsed = request_email_ai_parse(
                    platform,
                    subject,
                    body,
                    runtime_config,
                    operation_id=ai_operation_id,
                    request_ref_type="email_message",
                    request_ref_id=message_id,
                )
                if ai_parsed.confidence >= Decimal("0.60") or ai_parsed.confidence > rules_parsed.confidence:
                    parsed = ai_parsed
                    update_ai_usage_acceptance(
                        ai_operation_id,
                        attempt=1,
                        is_accepted=True,
                        output_summary=ai_parsed.summary,
                    )
                else:
                    update_ai_usage_acceptance(
                        ai_operation_id,
                        attempt=1,
                        is_accepted=False,
                        output_summary=ai_parsed.summary,
                    )
            except Exception as exc:
                logger.warning("email_parser.ai_failed", extra={"message_id": message_id, "error": str(exc)})
        event = EmailEvent(
            email_message_id=message_id,
            order_id=None,
            event_type=parsed.event_type,
            event_source="auto",
            extracted_data={
                "platform": parsed.platform,
                "order_id": parsed.order_id,
                "changes": parsed.changes,
                "summary": parsed.summary,
            },
            confidence=parsed.confidence,
            status="pending",
        )
        db.add(event)
        msg.processing_status = "processed"
        msg.processing_result = {
            "event_type": parsed.event_type,
            "order_id": parsed.order_id,
            "confidence": float(parsed.confidence),
            "summary": parsed.summary,
        }
        db.commit()
        db.refresh(event)
        return event
    except Exception as exc:
        msg.processing_status = "failed"
        msg.processing_result = {"error": str(exc)}
        db.commit()
        raise


def parse_pending_messages(db: Session) -> int:
    pending = db.query(EmailMessage).filter(EmailMessage.processing_status == "pending").all()
    count = 0
    for msg in pending:
        try:
            if parse_email_message(db, msg.id) is not None:
                count += 1
        except Exception as exc:
            logger.error("email_parser.parse_failed", extra={"message_id": msg.id, "error": str(exc)})
            msg.processing_status = "failed"
            msg.processing_result = {"error": str(exc)}
            db.commit()
    return count
