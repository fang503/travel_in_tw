from datetime import date, datetime

from pydantic import BaseModel


class OrderTravelerRead(BaseModel):
    id: int
    sequence_no: int
    traveler_label: str | None
    full_name: str | None
    first_name: str | None
    last_name: str | None
    passport_first_name: str | None
    passport_last_name: str | None
    passport_name: str | None
    nationality: str | None
    gender: str | None
    passport_expiry_date: date | None
    phone: str | None
    email: str | None

    model_config = {"from_attributes": True}


class OrderFlightRead(BaseModel):
    id: int
    segment_type: str | None
    airport_code: str | None
    airport_name: str | None
    flight_number: str | None
    flight_date: date | None
    flight_time: str | None
    contact_channel: str | None
    contact_value: str | None
    notes: str | None

    model_config = {"from_attributes": True}


class OrderFulfillmentRead(BaseModel):
    id: int
    service_type: str | None
    service_direction: str | None
    airport_code: str | None
    airport_name: str | None
    status: str | None
    contact_channel: str | None
    contact_value: str | None
    visa_option: str | None
    visa_valid_from: date | None
    submission_date: date | None
    issuance_date: date | None
    submitted_by: str | None
    received_by: str | None
    pax: int | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
