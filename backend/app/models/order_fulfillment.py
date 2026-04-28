from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class OrderFulfillment(Base):
    __tablename__ = "order_fulfillments"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), unique=True, index=True)
    service_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    service_direction: Mapped[str | None] = mapped_column(String(32), nullable=True)
    airport_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    airport_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    contact_channel: Mapped[str | None] = mapped_column(String(64), nullable=True)
    contact_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    visa_option: Mapped[str | None] = mapped_column(String(255), nullable=True)
    visa_valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    submission_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    issuance_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    submitted_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    received_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pax: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    order: Mapped["Order"] = relationship(back_populates="fulfillment")
