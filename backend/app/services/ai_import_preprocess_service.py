from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.services.ai_preprocess_settings_service import (
    AIImportRuntimeConfig,
    get_effective_ai_runtime_config,
    normalize_ai_provider,
    resolve_ai_base_url,
)
from app.services.ai_usage_service import (
    AI_FEATURE_ORDER_IMPORT_PREPROCESS,
    create_ai_operation_id,
    record_ai_completion,
    update_ai_usage_acceptance,
)

try:
    from openai import OpenAI
except Exception:  # noqa: BLE001
    OpenAI = None


@dataclass
class AISheetDecision:
    sheet_name: str
    template: str
    header_row_index: int
    column_mapping: dict[str, str]
    field_evidence: dict[str, Any] | None = None
    confidence: float | None = None


@dataclass
class AIPreprocessDecision:
    status: str
    summary: str
    detail_message: str
    sheets: list[AISheetDecision]


def is_ai_preprocess_enabled(runtime_config: AIImportRuntimeConfig | None = None) -> bool:
    config = runtime_config or get_effective_ai_runtime_config()
    return config.order_enabled


def get_ai_preprocess_decision_raw(
    platform: str,
    workbook_preview: dict[str, Any],
    runtime_config: AIImportRuntimeConfig | None = None,
    validation_feedback: dict[str, Any] | None = None,
    operation_id: str | None = None,
    attempt: int = 1,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
) -> AIPreprocessDecision:
    config = runtime_config or get_effective_ai_runtime_config()
    resolved_operation_id = operation_id or create_ai_operation_id()
    if not config.order_enabled:
        raise ValueError("AI 预处理开关未启用")
    provider = normalize_ai_provider(config.provider)
    base_url = resolve_ai_base_url(provider, config.base_url)
    if provider != "openai" and not base_url:
        raise ValueError(f"当前 AI 预处理提供方缺少 OpenAI 兼容 Base URL：{config.provider}")
    if not config.api_key:
        raise ValueError("AI 预处理已启用，但未配置 API Key")
    if OpenAI is None:
        raise ValueError("未安装 openai SDK，请先安装依赖")

    skill_prompt = resolve_skill_path(config.skill_path).read_text(encoding="utf-8")
    client = OpenAI(
        api_key=config.api_key,
        base_url=base_url if provider != "openai" or config.base_url else None,
        timeout=config.timeout_seconds,
    )
    user_payload = {
        "platform": platform,
        "workbook_preview": workbook_preview,
    }
    if validation_feedback:
        user_payload["validation_feedback"] = validation_feedback
    completion = record_ai_completion(
        lambda: client.chat.completions.create(
            model=config.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "developer", "content": skill_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
        ),
        feature=AI_FEATURE_ORDER_IMPORT_PREPROCESS,
        provider=config.provider,
        model=config.model,
        operation_id=resolved_operation_id,
        attempt=attempt,
        request_ref_type=request_ref_type,
        request_ref_id=request_ref_id,
        input_summary=f"platform={platform}, sheets={len(workbook_preview)}",
        metadata_json={"has_validation_feedback": bool(validation_feedback)},
    )
    content = completion.choices[0].message.content if completion.choices else None
    if not content:
        raise ValueError("AI 预处理未返回可用结果")

    payload = json.loads(content)
    sheets = [
        AISheetDecision(
            sheet_name=str(item["sheet_name"]),
            template=str(item["template"]),
            header_row_index=int(item["header_row_index"]),
            column_mapping={str(key): str(value) for key, value in dict(item.get("column_mapping") or {}).items()},
            field_evidence=dict(item.get("field_evidence") or {}) or None,
            confidence=float(item["confidence"]) if item.get("confidence") is not None else None,
        )
        for item in list(payload.get("sheets") or [])
    ]
    return AIPreprocessDecision(
        status=str(payload.get("status") or "unimportable"),
        summary=str(payload.get("summary") or ""),
        detail_message=str(payload.get("detail_message") or ""),
        sheets=sheets,
    )


def resolve_skill_path(skill_path: str) -> Path:
    path = Path(skill_path)
    if path.exists():
        return path

    backend_root = Path(__file__).resolve().parents[2]
    candidates: list[Path] = []
    path_parts = path.parts
    for index in range(len(path_parts) - 1, -1, -1):
        if path_parts[index].lower() == "backend":
            candidates.append(backend_root / Path(*path_parts[index + 1 :]))
            candidates.append(backend_root.parent / Path(*path_parts[index:]))
    if not path.is_absolute():
        candidates.extend(
            [
                backend_root / path,
                backend_root.parent / path,
            ]
        )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return path


def get_ai_preprocess_decision(
    platform: str,
    workbook_preview: dict[str, Any],
    runtime_config: AIImportRuntimeConfig | None = None,
    validation_feedback: dict[str, Any] | None = None,
    operation_id: str | None = None,
    attempt: int = 1,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
) -> AIPreprocessDecision:
    resolved_operation_id = operation_id or create_ai_operation_id()
    try:
        return get_ai_preprocess_decision_raw(
            platform,
            workbook_preview,
            runtime_config,
            validation_feedback,
            resolved_operation_id,
            attempt,
            request_ref_type,
            request_ref_id,
        )
    except Exception as exc:
        update_ai_usage_acceptance(
            resolved_operation_id,
            attempt=attempt,
            is_accepted=False,
            output_summary=f"系统未采用 AI 返回：{exc}",
        )
        raise


def build_workbook_preview(
    workbook: dict[str, Any],
    runtime_config: AIImportRuntimeConfig | None = None,
) -> dict[str, dict[str, Any]]:
    config = runtime_config or get_effective_ai_runtime_config()
    preview: dict[str, dict[str, Any]] = {}
    for sheet_name, raw_df in workbook.items():
        rows: list[list[str]] = []
        max_rows = min(len(raw_df.index), config.preview_rows)
        max_columns = config.preview_columns
        for row_index in range(max_rows):
            row_values = []
            row = raw_df.iloc[row_index].tolist()
            for value in row[:max_columns]:
                row_values.append("" if value is None else str(value).strip())
            rows.append(row_values)
        preview[sheet_name] = {
            "row_count": int(len(raw_df.index)),
            "column_count": int(len(raw_df.columns)),
            "non_empty_range": build_non_empty_range(raw_df),
            "preview_rows": rows,
            "tail_rows": build_tail_rows(raw_df, max_columns),
            "candidate_header_rows": build_candidate_header_rows(raw_df, max_columns),
        }
    return preview


def build_non_empty_range(raw_df: Any) -> dict[str, int | None]:
    non_empty_rows: list[int] = []
    non_empty_columns: list[int] = []
    for row_index in range(len(raw_df.index)):
        row = raw_df.iloc[row_index].tolist()
        if any(to_preview_text(value) for value in row):
            non_empty_rows.append(row_index)
        for column_index, value in enumerate(row):
            if to_preview_text(value):
                non_empty_columns.append(column_index)
    if not non_empty_rows or not non_empty_columns:
        return {
            "first_row_index": None,
            "last_row_index": None,
            "first_column_index": None,
            "last_column_index": None,
        }
    return {
        "first_row_index": min(non_empty_rows),
        "last_row_index": max(non_empty_rows),
        "first_column_index": min(non_empty_columns),
        "last_column_index": max(non_empty_columns),
    }


def build_tail_rows(raw_df: Any, max_columns: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if len(raw_df.index) <= 3:
        return rows
    for row_index in range(max(0, len(raw_df.index) - 3), len(raw_df.index)):
        values = [to_preview_text(value) for value in raw_df.iloc[row_index].tolist()[:max_columns]]
        if any(values):
            rows.append({"row_index": row_index, "values": values})
    return rows


def build_candidate_header_rows(raw_df: Any, max_columns: int) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    scan_rows = min(len(raw_df.index), 15)
    for row_index in range(scan_rows):
        values = [to_preview_text(value) for value in raw_df.iloc[row_index].tolist()[:max_columns]]
        non_empty_values = [value for value in values if value]
        unique_values = {value.lower() for value in non_empty_values}
        if len(non_empty_values) < 2:
            continue
        candidates.append(
            {
                "row_index": row_index,
                "non_empty_count": len(non_empty_values),
                "unique_count": len(unique_values),
                "values": values,
                "next_sample_rows": build_next_sample_rows(raw_df, row_index, max_columns),
            }
        )
    candidates.sort(key=lambda item: (item["unique_count"], item["non_empty_count"]), reverse=True)
    return candidates[:5]


def build_next_sample_rows(raw_df: Any, header_row_index: int, max_columns: int) -> list[list[str]]:
    sample_rows: list[list[str]] = []
    for row_index in range(header_row_index + 1, min(len(raw_df.index), header_row_index + 4)):
        values = [to_preview_text(value) for value in raw_df.iloc[row_index].tolist()[:max_columns]]
        if any(values):
            sample_rows.append(values)
    return sample_rows


def to_preview_text(value: Any) -> str:
    if value is None:
        return ""
    try:
        import pandas as pd

        if isinstance(value, float) and pd.isna(value):
            return ""
    except Exception:  # noqa: BLE001
        pass
    return str(value).strip()
