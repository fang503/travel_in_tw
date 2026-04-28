from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import or_, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger
from app.models.email_event import EmailEvent
from app.models.order import Order
from app.models.order_change_log import OrderChangeLog

logger = get_logger(__name__)


def match_event_to_order(db: Session, event_id: int) -> EmailEvent | None:
    claimed = db.execute(
        update(EmailEvent)
        .where(
            EmailEvent.id == event_id,
            EmailEvent.status == "pending",
        )
        .values(status="matching")
    ).rowcount
    db.commit()
    if not claimed:
        return db.query(EmailEvent).filter(EmailEvent.id == event_id).first()

    event = db.query(EmailEvent).filter(EmailEvent.id == event_id).first()
    if event is None:
        return None
    extracted = event.extracted_data or {}
    order_id_str = extracted.get("order_id")
    platform = extracted.get("platform")
    if not order_id_str:
        event.status = "manual_review"
        db.commit()
        return event
    order = find_order_for_email_event(db, str(order_id_str), platform)
    if order is None:
        event.status = "manual_review"
        db.commit()
        return event
    event.order_id = order.id
    threshold = Decimal(str(settings.email_auto_apply_confidence_threshold))
    if event.confidence >= threshold:
        applied = _apply_event_to_order(db, event, order)
        if applied or event.event_type == "cancellation":
            event.status = "auto_applied"
            event.applied_at = datetime.utcnow()
        else:
            event.status = "manual_review"
    else:
        event.status = "manual_review"
    db.commit()
    return event


def find_order_for_email_event(db: Session, order_id_text: str, platform: str | None) -> Order | None:
    candidates = db.query(Order).filter(
        or_(
            Order.platform_order_id == order_id_text,
            Order.supplier_order_id == order_id_text,
            Order.channel_order_id == order_id_text,
        )
    )
    order = apply_platform_hint(candidates, platform).first()
    if order is not None:
        return order
    fuzzy = db.query(Order).filter(
        or_(
            Order.platform_order_id.ilike(f"%{order_id_text}%"),
            Order.supplier_order_id.ilike(f"%{order_id_text}%"),
            Order.channel_order_id.ilike(f"%{order_id_text}%"),
        )
    )
    return apply_platform_hint(fuzzy, platform).first()


def apply_platform_hint(query, platform: str | None):
    if not platform:
        return query
    return query.filter(Order.source_platform.ilike(platform.strip()))


def _apply_event_to_order(db: Session, event: EmailEvent, order: Order) -> bool:
    extracted = event.extracted_data or {}
    event_type = event.event_type
    changed_fields = {}
    if event_type == "cancellation":
        if order.status != "cancelled":
            changed_fields["status"] = {"old": order.status, "new": "cancelled"}
            order.status = "cancelled"
    elif event_type == "order_change":
        changes = extracted.get("changes", {})
        for field_name, new_value in changes.items():
            if hasattr(order, field_name):
                old_value = getattr(order, field_name)
                coerced_value = coerce_order_change_value(field_name, new_value)
                if str(old_value) != str(coerced_value):
                    changed_fields[field_name] = {
                        "old": str(old_value) if old_value is not None else None,
                        "new": str(coerced_value),
                    }
                    setattr(order, field_name, coerced_value)
    if changed_fields:
        change_log = OrderChangeLog(
            order_id=order.id,
            change_type=event_type,
            changed_fields=changed_fields,
        )
        db.add(change_log)
        logger.info(
            "email_event.applied",
            extra={"event_id": event.id, "order_id": order.id, "changed_fields": list(changed_fields.keys())},
        )
    return bool(changed_fields)


def coerce_order_change_value(field_name: str, value: Any) -> Any:
    if value in (None, ""):
        return None
    if field_name in {"travel_date", "arrival_date", "departure_date", "visa_valid_from", "visa_submission_date", "visa_issuance_date"}:
        if hasattr(value, "isoformat"):
            return value
        return datetime.fromisoformat(str(value)).date()
    if field_name in {"booked_at"}:
        if isinstance(value, datetime):
            return value
        return datetime.fromisoformat(str(value))
    if field_name in {"pax", "quantity", "adult_count", "child_count"}:
        return int(value)
    return value


def review_event(db: Session, event_id: int, action: str, note: str | None, reviewer: str) -> EmailEvent | None:
    if action not in {"apply", "reject"}:
        raise ValueError(f"Unsupported review action: {action}")

    claimed = db.execute(
        update(EmailEvent)
        .where(
            EmailEvent.id == event_id,
            EmailEvent.status.in_(("pending", "manual_review")),
        )
        .values(status="reviewing")
    ).rowcount
    db.commit()
    if not claimed:
        existing = db.query(EmailEvent).filter(EmailEvent.id == event_id).first()
        if existing is None:
            return None
        raise ValueError("Email event has already been processed")

    event = db.query(EmailEvent).filter(EmailEvent.id == event_id).first()
    if event is None:
        return None
    event.review_note = note
    event.reviewed_by = reviewer
    event.reviewed_at = datetime.utcnow()
    if action == "apply":
        if event.order_id:
            order = db.query(Order).filter(Order.id == event.order_id).first()
            if order:
                _apply_event_to_order(db, event, order)
        event.status = "auto_applied"
        event.applied_at = datetime.utcnow()
    elif action == "reject":
        event.status = "rejected"
    db.commit()
    return event


def manual_match_order(db: Session, event_id: int, order_id: int) -> EmailEvent | None:
    event = db.query(EmailEvent).filter(EmailEvent.id == event_id).first()
    if event is None:
        return None
    if event.status not in {"pending", "manual_review"}:
        raise ValueError("Email event has already been processed")
    order = db.query(Order).filter(Order.id == order_id).first()
    if order is None:
        raise ValueError(f"Order {order_id} not found")
    event.order_id = order_id
    db.commit()
    db.refresh(event)
    return event


def list_email_events(
    db: Session,
    order_id: int | None = None,
    event_type: str | None = None,
    status: str | None = None,
    platform: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> dict:
    query = db.query(EmailEvent)
    if order_id is not None:
        query = query.filter(EmailEvent.order_id == order_id)
    if event_type:
        query = query.filter(EmailEvent.event_type == event_type)
    if status:
        query = query.filter(EmailEvent.status == status)
    if platform:
        query = query.filter(EmailEvent.extracted_data["platform"].as_string() == platform)
    total = query.count()
    total_pages = max(1, (total + page_size - 1) // page_size)
    items = (
        query.order_by(EmailEvent.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def list_pending_review_events(db: Session) -> list[EmailEvent]:
    return db.query(EmailEvent).filter(
        EmailEvent.status.in_(["pending", "manual_review"]),
    ).order_by(EmailEvent.id.desc()).all()


def process_pending_email_events(db: Session) -> int:
    pending_events = db.query(EmailEvent).filter(EmailEvent.status == "pending").all()
    matched_count = 0
    for event in pending_events:
        try:
            if match_event_to_order(db, event.id) is not None:
                matched_count += 1
        except Exception:
            logger.exception("email_event.auto_match_failed", extra={"event_id": event.id})
    return matched_count
