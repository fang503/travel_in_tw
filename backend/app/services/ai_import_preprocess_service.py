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


@dataclass
class AIPreprocessDecision:
    status: str
    summary: str
    detail_message: str
    sheets: list[AISheetDecision]


def is_ai_preprocess_enabled(runtime_config: AIImportRuntimeConfig | None = None) -> bool:
    config = runtime_config or get_effective_ai_runtime_config()
    return config.order_enabled


def get_ai_preprocess_decision(
    platform: str,
    workbook_preview: dict[str, list[list[str]]],
    runtime_config: AIImportRuntimeConfig | None = None,
) -> AIPreprocessDecision:
    config = runtime_config or get_effective_ai_runtime_config()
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

    skill_prompt = Path(config.skill_path).read_text(encoding="utf-8")
    client = OpenAI(
        api_key=config.api_key,
        base_url=base_url if provider != "openai" or config.base_url else None,
        timeout=config.timeout_seconds,
    )
    user_payload = {
        "platform": platform,
        "workbook_preview": workbook_preview,
    }
    completion = client.chat.completions.create(
        model=config.model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "developer", "content": skill_prompt},
            {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
        ],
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
        )
        for item in list(payload.get("sheets") or [])
    ]
    return AIPreprocessDecision(
        status=str(payload.get("status") or "unimportable"),
        summary=str(payload.get("summary") or ""),
        detail_message=str(payload.get("detail_message") or ""),
        sheets=sheets,
    )


def build_workbook_preview(
    workbook: dict[str, Any],
    runtime_config: AIImportRuntimeConfig | None = None,
) -> dict[str, list[list[str]]]:
    config = runtime_config or get_effective_ai_runtime_config()
    preview: dict[str, list[list[str]]] = {}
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
        preview[sheet_name] = rows
    return preview
