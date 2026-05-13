from __future__ import annotations

import time
from collections.abc import Callable
from datetime import date, datetime, time as datetime_time
from typing import Any
from uuid import uuid4

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.db import session as db_session
from app.models import AiUsageRecord
from app.schemas.ai_usage import AiUsageErrorMetric, AiUsageGroupMetric, AiUsageMetric, AiUsageSummaryResponse
from app.services.ai_preprocess_settings_service import normalize_ai_provider


AI_FEATURE_ORDER_IMPORT_PREPROCESS = "order_import_preprocess"
AI_FEATURE_EMAIL_PARSE = "email_parse"
AI_STATUS_SUCCESS = "success"
AI_STATUS_FAILED = "failed"


def create_ai_operation_id() -> str:
    return uuid4().hex


def record_ai_completion(
    call: Callable[[], Any],
    *,
    feature: str,
    provider: str,
    model: str,
    operation_id: str | None = None,
    attempt: int = 1,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
    input_summary: str | None = None,
    metadata_json: dict | None = None,
) -> Any:
    started_at = time.perf_counter()
    resolved_operation_id = operation_id or create_ai_operation_id()
    try:
        completion = call()
    except Exception as exc:
        insert_ai_usage_record(
            feature=feature,
            operation_id=resolved_operation_id,
            attempt=attempt,
            provider=provider,
            model=model,
            status=AI_STATUS_FAILED,
            latency_ms=elapsed_ms(started_at),
            error_type=exc.__class__.__name__,
            error_message=str(exc),
            request_ref_type=request_ref_type,
            request_ref_id=request_ref_id,
            input_summary=input_summary,
            metadata_json=metadata_json,
        )
        raise

    insert_ai_usage_record(
        feature=feature,
        operation_id=resolved_operation_id,
        attempt=attempt,
        provider=provider,
        model=model,
        status=AI_STATUS_SUCCESS,
        latency_ms=elapsed_ms(started_at),
        request_ref_type=request_ref_type,
        request_ref_id=request_ref_id,
        input_summary=input_summary,
        metadata_json=metadata_json,
        **extract_completion_usage(completion),
    )
    return completion


def insert_ai_usage_record(
    *,
    feature: str,
    operation_id: str,
    attempt: int,
    provider: str,
    model: str,
    status: str,
    usage_available: bool = False,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
    total_tokens: int | None = None,
    latency_ms: int | None = None,
    error_type: str | None = None,
    error_message: str | None = None,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
    input_summary: str | None = None,
    output_summary: str | None = None,
    metadata_json: dict | None = None,
) -> AiUsageRecord:
    with db_session.SessionLocal() as db:
        record = AiUsageRecord(
            feature=normalize_feature(feature),
            operation_id=operation_id,
            attempt=int(attempt or 1),
            provider=normalize_ai_provider(provider),
            model=str(model or "").strip(),
            status=status,
            is_accepted=None,
            usage_available=usage_available,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            latency_ms=latency_ms,
            error_type=truncate_text(error_type, 128),
            error_message=truncate_text(error_message, 2000),
            request_ref_type=truncate_text(request_ref_type, 64),
            request_ref_id=str(request_ref_id) if request_ref_id is not None else None,
            input_summary=truncate_text(input_summary, 2000),
            output_summary=truncate_text(output_summary, 2000),
            metadata_json=metadata_json,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record


def update_ai_usage_acceptance(
    operation_id: str,
    *,
    attempt: int | None = None,
    is_accepted: bool,
    output_summary: str | None = None,
) -> int:
    with db_session.SessionLocal() as db:
        statement = select(AiUsageRecord).where(AiUsageRecord.operation_id == operation_id)
        if attempt is not None:
            statement = statement.where(AiUsageRecord.attempt == attempt)
        records = list(db.scalars(statement).all())
        for record in records:
            record.is_accepted = is_accepted
            if output_summary is not None:
                record.output_summary = truncate_text(output_summary, 2000)
            db.add(record)
        db.commit()
        return len(records)


def get_ai_usage_summary(
    db: Session,
    *,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    feature: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> AiUsageSummaryResponse:
    filters = build_usage_filters(start_at=start_at, end_at=end_at, feature=feature, provider=provider, model=model)
    total_metric = load_usage_metric(db, filters)
    return AiUsageSummaryResponse(
        **total_metric.model_dump(),
        start_at=start_at,
        end_at=end_at,
        feature=feature,
        provider=normalize_ai_provider(provider) if provider else None,
        model=model,
        by_feature=load_group_usage_metrics(db, filters, AiUsageRecord.feature),
        by_model=load_model_usage_metrics(db, filters),
        by_day=load_group_usage_metrics(db, filters, func.date(AiUsageRecord.created_at)),
        top_errors=get_top_errors(db, filters),
    )


def list_ai_usage_records(
    db: Session,
    *,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    feature: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    limit: int = 100,
) -> list[AiUsageRecord]:
    filters = build_usage_filters(start_at=start_at, end_at=end_at, feature=feature, provider=provider, model=model)
    return list(
        db.scalars(
            select(AiUsageRecord)
            .where(*filters)
            .order_by(AiUsageRecord.created_at.desc(), AiUsageRecord.id.desc())
            .limit(limit)
        ).all()
    )


def build_usage_filters(
    *,
    start_at: datetime | None,
    end_at: datetime | None,
    feature: str | None,
    provider: str | None,
    model: str | None,
) -> list[Any]:
    filters: list[Any] = []
    if start_at is not None:
        filters.append(AiUsageRecord.created_at >= start_at)
    if end_at is not None:
        filters.append(AiUsageRecord.created_at <= end_at)
    if feature:
        filters.append(AiUsageRecord.feature == normalize_feature(feature))
    if provider:
        filters.append(AiUsageRecord.provider == normalize_ai_provider(provider))
    if model:
        filters.append(AiUsageRecord.model == model)
    return filters


def load_usage_metric(db: Session, filters: list[Any]) -> AiUsageMetric:
    row = db.execute(select(*build_metric_columns()).where(*filters)).mappings().one()
    return build_metric_from_row(row)


def load_group_usage_metrics(db: Session, filters: list[Any], key_expression: Any) -> list[AiUsageGroupMetric]:
    rows = (
        db.execute(
            select(key_expression.label("key"), *build_metric_columns())
            .where(*filters)
            .group_by(key_expression)
            .order_by(key_expression)
        )
        .mappings()
        .all()
    )
    return [build_group_metric(row["key"], row) for row in rows if row["key"]]


def load_model_usage_metrics(db: Session, filters: list[Any]) -> list[AiUsageGroupMetric]:
    rows = (
        db.execute(
            select(AiUsageRecord.provider, AiUsageRecord.model, *build_metric_columns())
            .where(*filters)
            .group_by(AiUsageRecord.provider, AiUsageRecord.model)
            .order_by(AiUsageRecord.provider, AiUsageRecord.model)
        )
        .mappings()
        .all()
    )
    metrics: list[AiUsageGroupMetric] = []
    for row in rows:
        key = f"{row['provider'] or ''}/{row['model'] or ''}"
        if key == "/":
            continue
        metrics.append(build_group_metric(key, row))
    return metrics


def build_metric_columns() -> list[Any]:
    return [
        func.count(AiUsageRecord.id).label("total_calls"),
        func.coalesce(func.sum(case((AiUsageRecord.status == AI_STATUS_SUCCESS, 1), else_=0)), 0).label(
            "success_calls"
        ),
        func.coalesce(func.sum(case((AiUsageRecord.status == AI_STATUS_FAILED, 1), else_=0)), 0).label(
            "failed_calls"
        ),
        func.coalesce(func.sum(case((AiUsageRecord.is_accepted.is_(True), 1), else_=0)), 0).label("accepted_calls"),
        func.coalesce(func.sum(case((AiUsageRecord.is_accepted.is_(False), 1), else_=0)), 0).label("rejected_calls"),
        func.coalesce(func.sum(case((AiUsageRecord.usage_available.is_(True), 1), else_=0)), 0).label(
            "usage_available_calls"
        ),
        func.coalesce(func.sum(AiUsageRecord.prompt_tokens), 0).label("prompt_tokens"),
        func.coalesce(func.sum(AiUsageRecord.completion_tokens), 0).label("completion_tokens"),
        func.coalesce(func.sum(AiUsageRecord.total_tokens), 0).label("total_tokens"),
        func.avg(AiUsageRecord.latency_ms).label("avg_latency_ms"),
    ]


def build_group_metric(key: Any, row: Any) -> AiUsageGroupMetric:
    key_text = str(key)
    return AiUsageGroupMetric(key=key_text, label=key_text, **build_metric_from_row(row).model_dump())


def build_metric_from_row(row: Any) -> AiUsageMetric:
    total_calls = int(row["total_calls"] or 0)
    success_calls = int(row["success_calls"] or 0)
    accepted_calls = int(row["accepted_calls"] or 0)
    avg_latency_ms = row["avg_latency_ms"]
    return AiUsageMetric(
        total_calls=total_calls,
        success_calls=success_calls,
        failed_calls=int(row["failed_calls"] or 0),
        accepted_calls=accepted_calls,
        rejected_calls=int(row["rejected_calls"] or 0),
        usage_available_calls=int(row["usage_available_calls"] or 0),
        prompt_tokens=int(row["prompt_tokens"] or 0),
        completion_tokens=int(row["completion_tokens"] or 0),
        total_tokens=int(row["total_tokens"] or 0),
        avg_latency_ms=round(float(avg_latency_ms), 2) if avg_latency_ms is not None else None,
        success_rate=round(success_calls / total_calls, 4) if total_calls else 0,
        accepted_rate=round(accepted_calls / total_calls, 4) if total_calls else 0,
    )


def get_top_errors(db: Session, filters: list[Any]) -> list[AiUsageErrorMetric]:
    rows = (
        db.execute(
            select(AiUsageRecord.error_type, AiUsageRecord.error_message, func.count(AiUsageRecord.id))
            .where(*filters, AiUsageRecord.status == AI_STATUS_FAILED)
            .group_by(AiUsageRecord.error_type, AiUsageRecord.error_message)
            .order_by(func.count(AiUsageRecord.id).desc())
            .limit(10)
        )
        .tuples()
        .all()
    )
    return [
        AiUsageErrorMetric(error_type=error_type, error_message=error_message, count=count)
        for error_type, error_message, count in rows
    ]


def extract_completion_usage(completion: Any) -> dict[str, Any]:
    usage = getattr(completion, "usage", None)
    prompt_tokens = get_usage_value(usage, "prompt_tokens")
    completion_tokens = get_usage_value(usage, "completion_tokens")
    total_tokens = get_usage_value(usage, "total_tokens")
    usage_available = any(value is not None for value in [prompt_tokens, completion_tokens, total_tokens])
    return {
        "usage_available": usage_available,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
    }


def get_usage_value(usage: Any, key: str) -> int | None:
    if usage is None:
        return None
    value = getattr(usage, key, None)
    if value is None and isinstance(usage, dict):
        value = usage.get(key)
    if value is None:
        return None
    return int(value)


def parse_usage_datetime(value: datetime | date | None, *, end_of_day: bool = False) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, datetime_time.max if end_of_day else datetime_time.min)


def elapsed_ms(started_at: float) -> int:
    return int(round((time.perf_counter() - started_at) * 1000))


def normalize_feature(value: str | None) -> str:
    return str(value or "").strip().lower()


def truncate_text(value: str | None, max_length: int) -> str | None:
    if value is None:
        return None
    text = str(value)
    return text[:max_length]
