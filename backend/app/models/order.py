from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint(
            "source_platform",
            "platform_account_id",
            "platform_order_id",
            name="uq_order_platform_account_order_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    platform_account_id: Mapped[int] = mapped_column(ForeignKey("platform_accounts.id"), index=True)
    source_platform: Mapped[str] = mapped_column(String(32), index=True)
    platform_order_id: Mapped[str] = mapped_column(String(100), index=True)
    supplier_order_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    channel_order_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    cart_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    customer_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    customer_nationality: Mapped[str | None] = mapped_column(String(64), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    product_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    package_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    spec_1: Mapped[str | None] = mapped_column(String(255), nullable=True)
    spec_2: Mapped[str | None] = mapped_column(String(255), nullable=True)
    spec_3: Mapped[str | None] = mapped_column(String(255), nullable=True)
    travel_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    quantity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    adult_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    child_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pax: Mapped[int | None] = mapped_column(Integer, nullable=True)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(16), nullable=True)
    status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    booked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    service_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    service_direction: Mapped[str | None] = mapped_column(String(32), nullable=True)
    airport_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    airport_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    flight_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    arrival_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    arrival_time: Mapped[str | None] = mapped_column(String(16), nullable=True)
    departure_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    departure_time: Mapped[str | None] = mapped_column(String(16), nullable=True)
    contact_channel: Mapped[str | None] = mapped_column(String(64), nullable=True)
    contact_value: Mapped[str | None] = mapped_column(String(255), nullable=True)
    fulfillment_status: Mapped[str | None] = mapped_column(String(64), nullable=True)
    visa_option: Mapped[str | None] = mapped_column(String(255), nullable=True)
    visa_valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    visa_submission_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    visa_issuance_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_batch_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    raw_payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    travelers: Mapped[list["OrderTraveler"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderTraveler.sequence_no",
    )
    flights: Mapped[list["OrderFlight"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderFlight.id",
    )
    fulfillment: Mapped["OrderFulfillment | None"] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        uselist=False,
    )
