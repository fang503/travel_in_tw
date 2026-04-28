from datetime import date, datetime

from pydantic import BaseModel


class OrderStatsKpi(BaseModel):
    label: str
    value: int | float | str
    note: str


class OrderStatsTrendPoint(BaseModel):
    date: date
    uploaded_files: int = 0
    processed_files: int = 0
    failed_files: int = 0
    created_orders: int = 0
    updated_orders: int = 0
    exception_count: int = 0


class OrderStatsOrderTrendPoint(BaseModel):
    date: date
    total_orders: int = 0
    confirmed_orders: int = 0
    cancelled_orders: int = 0


class OrderStatsDistributionItem(BaseModel):
    label: str
    value: int


class RecentProcessedFileItem(BaseModel):
    file_name: str
    source_platform: str
    account_name: str
    uploaded_at: datetime
    processed_at: datetime | None
    status: str
    created_orders: int = 0
    updated_orders: int = 0
    exception_count: int = 0


class RecentExceptionItem(BaseModel):
    created_at: datetime
    file_name: str
    source_platform: str
    account_name: str
    exception_type: str
    message: str
    row_number: int | None
    status: str


class RecentOrderChangeItem(BaseModel):
    created_at: datetime
    change_type: str
    platform_order_id: str
    source_platform: str
    change_summary: str


class OrderStatsOverviewResponse(BaseModel):
    kpis: list[OrderStatsKpi]
    order_trend: list[OrderStatsOrderTrendPoint]
    recent_order_changes: list[RecentOrderChangeItem]
