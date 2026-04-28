from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.order_detail import OrderFlightRead, OrderFulfillmentRead, OrderTravelerRead


class OrderRead(BaseModel):
    id: int
    platform_account_id: int
    source_platform: str
    platform_order_id: str
    supplier_order_id: str | None
    channel_order_id: str | None
    cart_id: str | None
    customer_name: str | None
    customer_nationality: str | None
    phone: str | None
    email: str | None
    product_name: str | None
    product_code: str | None
    package_name: str | None
    spec_1: str | None
    spec_2: str | None
    spec_3: str | None
    travel_date: date | None
    quantity: int | None
    adult_count: int | None
    child_count: int | None
    unit: str | None
    pax: int | None
    amount: Decimal | None
    currency: str | None
    status: str | None
    booked_at: datetime | None
    service_type: str | None
    service_direction: str | None
    airport_code: str | None
    airport_name: str | None
    flight_number: str | None
    arrival_date: date | None
    arrival_time: str | None
    departure_date: date | None
    departure_time: str | None
    contact_channel: str | None
    contact_value: str | None
    fulfillment_status: str | None
    visa_option: str | None
    visa_valid_from: date | None
    visa_submission_date: date | None
    visa_issuance_date: date | None
    remarks: str | None
    source_file_name: str | None
    source_batch_id: int | None
    raw_payload: dict
    travelers: list[OrderTravelerRead]
    flights: list[OrderFlightRead]
    fulfillment: OrderFulfillmentRead | None
    updated_at: datetime

    model_config = {"from_attributes": True}
