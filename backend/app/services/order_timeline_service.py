from __future__ import annotations

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.email_event import EmailEvent
from app.models.email_message import EmailMessage
from app.models.order import Order
from app.models.order_change_log import OrderChangeLog
from app.schemas.order_timeline import OrderTimelineItem, OrderTimelineResponse


def get_order_timeline(db: Session, order: Order) -> OrderTimelineResponse:
    items: list[OrderTimelineItem] = []

    change_logs = db.scalars(
        select(OrderChangeLog)
        .where(OrderChangeLog.order_id == order.id)
        .order_by(desc(OrderChangeLog.created_at))
    ).all()
    for change_log in change_logs:
        items.append(
            OrderTimelineItem(
                occurred_at=change_log.created_at,
                source="order_change",
                event_type=change_log.change_type,
                title=build_change_title(change_log.change_type),
                summary=build_changed_fields_summary(change_log.changed_fields),
                payload={"changed_fields": change_log.changed_fields},
            )
        )

    email_rows = db.execute(
        select(EmailEvent, EmailMessage)
        .join(EmailMessage, EmailMessage.id == EmailEvent.email_message_id)
        .where(EmailEvent.order_id == order.id)
        .order_by(desc(EmailEvent.created_at))
    ).all()
    for event, message in email_rows:
        extracted = event.extracted_data or {}
        items.append(
            OrderTimelineItem(
                occurred_at=event.applied_at or event.reviewed_at or event.created_at,
                source="email_event",
                event_type=event.event_type,
                title=f"邮件事件：{event.event_type}",
                summary=extracted.get("summary") or message.subject,
                payload={
                    "email_message_id": message.id,
                    "subject": message.subject,
                    "from_address": message.from_address,
                    "status": event.status,
                    "confidence": str(event.confidence),
                    "extracted_data": extracted,
                },
            )
        )

    if order.fulfillment is not None:
        fulfillment = order.fulfillment
        items.append(
            OrderTimelineItem(
                occurred_at=fulfillment.updated_at,
                source="fulfillment",
                event_type="fulfillment_snapshot",
                title="履约状态",
                summary=fulfillment.status or order.fulfillment_status or order.status,
                payload={
                    "service_type": fulfillment.service_type,
                    "service_direction": fulfillment.service_direction,
                    "status": fulfillment.status,
                    "contact_channel": fulfillment.contact_channel,
                    "contact_value": fulfillment.contact_value,
                    "visa_option": fulfillment.visa_option,
                },
            )
        )

    items.sort(key=lambda item: item.occurred_at, reverse=True)
    return OrderTimelineResponse(
        order_id=order.id,
        platform_order_id=order.platform_order_id,
        items=items,
    )


def build_change_title(change_type: str) -> str:
    labels = {
        "created": "创建订单",
        "updated": "更新订单",
        "cancelled": "取消订单",
        "rescheduled": "订单改期",
        "order_change": "邮件改单回写",
    }
    return labels.get(change_type, change_type)


def build_changed_fields_summary(changed_fields: dict) -> str | None:
    if not changed_fields:
        return None
    parts = []
    for field_name, value in changed_fields.items():
        if isinstance(value, dict):
            parts.append(f"{field_name}: {value.get('old') or '-'} -> {value.get('new') or '-'}")
    return "\n".join(parts) if parts else None
