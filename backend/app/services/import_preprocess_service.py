from __future__ import annotations

import re
import inspect
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook
from sqlalchemy.orm import Session

from app.services.ai_import_preprocess_service import (
    AIPreprocessDecision,
    AISheetDecision,
    build_workbook_preview,
    get_ai_preprocess_decision,
    is_ai_preprocess_enabled,
)
from app.services.ai_preprocess_settings_service import AIImportRuntimeConfig, get_effective_ai_runtime_config
from app.services.ai_usage_service import create_ai_operation_id, update_ai_usage_acceptance
from app.services.parsers import (
    KKDAY_REQUIRED_COLUMNS,
    KLOOK_REQUIRED_COLUMNS,
    REZIO_SALES_REQUIRED_COLUMNS,
    REZIO_TRAVELLER_REQUIRED_COLUMNS,
    parse_platform_file,
    to_text,
)


@dataclass
class ImportPreprocessResult:
    status: str
    summary: str
    detail_message: str
    normalized_file_path: str | None = None
    transformed: bool = False


AI_PREPROCESS_MAX_ATTEMPTS = 2


def analyze_import_file_legacy(
    platform: str,
    file_path: Path,
    preprocessed_dir: Path,
    db: Session | None = None,
) -> ImportPreprocessResult:
    runtime_config = get_effective_ai_runtime_config(db)
    try:
        parse_platform_file(platform, file_path)
        return ImportPreprocessResult(
            status="importable",
            summary="文件结构符合导入要求，可直接导入",
            detail_message="系统已完成自动识别，该文件无需额外预处理。",
        )
    except Exception as direct_exc:  # noqa: BLE001
        direct_message = str(direct_exc)

    try:
        normalized_path, normalization_notes = normalize_platform_file(platform, file_path, preprocessed_dir)
        parse_platform_file(platform, normalized_path)
        detail_lines = [
            "系统已自动完成表格预处理，并生成可导入版本。",
            f"原始识别结果：{direct_message}",
            normalization_notes,
        ]
        return ImportPreprocessResult(
            status="importable",
            summary="文件已自动预处理为可导入格式，请直接导入",
            detail_message="\n".join(line for line in detail_lines if line),
            normalized_file_path=str(normalized_path),
            transformed=True,
        )
    except Exception as preprocess_exc:  # noqa: BLE001
        fallback_message = "\n".join(
            [
                "系统已尝试规则预处理，但仍无法转换为可导入格式。",
                f"原始识别结果：{direct_message}",
                f"规则预处理结果：{preprocess_exc}",
            ]
        )

    if not is_ai_preprocess_enabled(runtime_config):
        return ImportPreprocessResult(
            status="unimportable",
            summary="无法导入",
            detail_message=fallback_message,
        )

    try:
        ai_result = normalize_platform_file_with_ai(platform, file_path, preprocessed_dir, runtime_config)
        parse_platform_file(platform, Path(ai_result.normalized_file_path))
        return ai_result
    except Exception as ai_exc:  # noqa: BLE001
        return ImportPreprocessResult(
            status="unimportable",
            summary="无法导入",
            detail_message="\n".join(
                [
                    fallback_message,
                    f"AI 预处理结果：{ai_exc}",
                ]
            ),
        )


def analyze_import_file(
    platform: str,
    file_path: Path,
    preprocessed_dir: Path,
    db: Session | None = None,
) -> ImportPreprocessResult:
    runtime_config = get_effective_ai_runtime_config(db)
    ai_error_message: str | None = None
    if is_ai_preprocess_enabled(runtime_config):
        try:
            ai_result = normalize_platform_file_with_ai(platform, file_path, preprocessed_dir, runtime_config)
            parse_platform_file(platform, Path(ai_result.normalized_file_path))
            return ai_result
        except Exception as ai_exc:  # noqa: BLE001
            ai_error_message = str(ai_exc)

    try:
        parse_platform_file(platform, file_path)
        detail_lines = ["系统已完成自动识别，该文件可直接导入。"]
        if ai_error_message:
            detail_lines.append(f"AI skill 解析未采用：{ai_error_message}")
        elif not is_ai_preprocess_enabled(runtime_config):
            detail_lines.append("AI skill 订单解析未启用。")
        return ImportPreprocessResult(
            status="importable",
            summary="文件结构符合导入要求，可直接导入",
            detail_message="\n".join(detail_lines),
        )
    except Exception as direct_exc:  # noqa: BLE001
        direct_message = str(direct_exc)

    try:
        normalized_path, normalization_notes = normalize_platform_file(platform, file_path, preprocessed_dir)
        parse_platform_file(platform, normalized_path)
        detail_lines = ["系统已通过规则预处理生成可导入版本。"]
        if ai_error_message:
            detail_lines.append(f"AI skill 解析未采用：{ai_error_message}")
        elif not is_ai_preprocess_enabled(runtime_config):
            detail_lines.append("AI skill 订单解析未启用。")
        detail_lines.extend(
            [
                f"原始识别结果：{direct_message}",
                normalization_notes,
            ]
        )
        return ImportPreprocessResult(
            status="importable",
            summary="文件已通过规则预处理为可导入格式，请直接导入",
            detail_message="\n".join(line for line in detail_lines if line),
            normalized_file_path=str(normalized_path),
            transformed=True,
        )
    except Exception as preprocess_exc:  # noqa: BLE001
        detail_lines = []
        if ai_error_message:
            detail_lines.append(f"AI skill 解析结果：{ai_error_message}")
        elif not is_ai_preprocess_enabled(runtime_config):
            detail_lines.append("AI skill 订单解析未启用。")
        detail_lines.extend(
            [
                "系统规则也无法将文件转换为可导入格式。",
                f"原始识别结果：{direct_message}",
                f"规则预处理结果：{preprocess_exc}",
            ]
        )
        return ImportPreprocessResult(
            status="unimportable",
            summary="无法导入",
            detail_message="\n".join(detail_lines),
        )


def normalize_platform_file(platform: str, file_path: Path, preprocessed_dir: Path) -> tuple[Path, str]:
    normalized_platform = platform.strip().lower()
    preprocessed_dir.mkdir(parents=True, exist_ok=True)

    if normalized_platform == "kkday":
        normalized_frame, mapped_columns = normalize_single_template_file(file_path, KKDAY_ALIAS_MAP, KKDAY_REQUIRED_COLUMNS)
        output_path = preprocessed_dir / f"{file_path.stem}__normalized.xlsx"
        write_single_sheet_workbook(output_path, "kkday", normalized_frame)
        return output_path, format_mapping_notes(mapped_columns, KKDAY_REQUIRED_COLUMNS)

    if normalized_platform == "klook":
        normalized_frame, mapped_columns = normalize_single_template_file(file_path, KLOOK_ALIAS_MAP, KLOOK_REQUIRED_COLUMNS)
        output_path = preprocessed_dir / f"{file_path.stem}__normalized.xlsx"
        write_single_sheet_workbook(output_path, "klook", normalized_frame)
        return output_path, format_mapping_notes(mapped_columns, KLOOK_REQUIRED_COLUMNS)

    if normalized_platform == "rezio":
        workbook = load_source_workbook(file_path)
        sheets_to_write: list[tuple[str, pd.DataFrame]] = []
        notes: list[str] = []

        sales_match = find_best_template_match(workbook, REZIO_SALES_ALIAS_MAP, REZIO_SALES_REQUIRED_COLUMNS)
        if sales_match is not None:
            normalized_sales = build_normalized_frame(sales_match.raw_df, sales_match.header_row_index, sales_match.alias_map, REZIO_SALES_REQUIRED_COLUMNS)
            sheets_to_write.append(("sales", normalized_sales))
            notes.append(format_mapping_notes(sales_match.mapped_columns, REZIO_SALES_REQUIRED_COLUMNS, prefix="销售表"))

        traveller_match = find_best_template_match(workbook, REZIO_TRAVELLER_ALIAS_MAP, REZIO_TRAVELLER_REQUIRED_COLUMNS)
        if traveller_match is not None:
            normalized_traveller = build_normalized_frame(
                traveller_match.raw_df,
                traveller_match.header_row_index,
                traveller_match.alias_map,
                REZIO_TRAVELLER_REQUIRED_COLUMNS,
            )
            sheets_to_write.append(("travellers", normalized_traveller))
            notes.append(format_mapping_notes(traveller_match.mapped_columns, REZIO_TRAVELLER_REQUIRED_COLUMNS, prefix="旅客表"))

        if not sheets_to_write:
            raise ValueError("未识别到 Rezio 销售表或旅客表所需字段")

        output_path = preprocessed_dir / f"{file_path.stem}__normalized.xlsx"
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for sheet_name, frame in sheets_to_write:
                frame.to_excel(writer, index=False, sheet_name=sheet_name)
        return output_path, "\n".join(notes)

    raise ValueError(f"暂不支持的平台预处理：{platform}")


def write_single_sheet_workbook(output_path: Path, sheet_name: str, frame: pd.DataFrame) -> None:
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name=sheet_name)


def load_source_workbook(file_path: Path) -> dict[str, pd.DataFrame]:
    if file_path.suffix.lower() == ".csv":
        return {"sheet1": pd.read_csv(file_path, dtype=str, header=None)}

    workbook = load_workbook(file_path, data_only=True)
    result: dict[str, pd.DataFrame] = {}
    for worksheet in workbook.worksheets:
        rows = [list(row) for row in worksheet.iter_rows(values_only=True)]
        result[worksheet.title] = pd.DataFrame(rows)
    return result


@dataclass
class TemplateMatch:
    raw_df: pd.DataFrame
    alias_map: dict[str, str]
    header_row_index: int
    mapped_columns: dict[str, str]
    score: int


def normalize_single_template_file(
    file_path: Path,
    alias_map: dict[str, str],
    required_columns: list[str],
) -> tuple[pd.DataFrame, dict[str, str]]:
    workbook = load_source_workbook(file_path)
    match = find_best_template_match(workbook, alias_map, required_columns)
    if match is None:
        raise ValueError(f"缺少必要字段：{', '.join(required_columns)}")
    return (
        build_normalized_frame(match.raw_df, match.header_row_index, alias_map, required_columns),
        match.mapped_columns,
    )


def find_best_template_match(
    workbook: dict[str, pd.DataFrame],
    alias_map: dict[str, str],
    required_columns: list[str],
) -> TemplateMatch | None:
    best_match: TemplateMatch | None = None
    for raw_df in workbook.values():
        header_row_index, mapped_columns = find_header_row(raw_df, alias_map)
        if header_row_index is None:
            continue
        matched_targets = set(mapped_columns.values())
        score = len(matched_targets)
        if score < max(3, min(len(required_columns), 4)):
            continue
        if best_match is None or score > best_match.score:
            best_match = TemplateMatch(
                raw_df=raw_df,
                alias_map=alias_map,
                header_row_index=header_row_index,
                mapped_columns=mapped_columns,
                score=score,
            )
    return best_match


def find_header_row(raw_df: pd.DataFrame, alias_map: dict[str, str]) -> tuple[int | None, dict[str, str]]:
    best_index: int | None = None
    best_mapping: dict[str, str] = {}
    best_score = 0
    scan_rows = min(len(raw_df), 12)

    for index in range(scan_rows):
        row_headers = [to_text(value) for value in raw_df.iloc[index].tolist()]
        mapped_columns = {
            header: alias_map[normalize_alias(header)]
            for header in row_headers
            if normalize_alias(header) in alias_map
        }
        score = len(set(mapped_columns.values()))
        if score > best_score:
            best_index = index
            best_mapping = mapped_columns
            best_score = score

    return best_index, best_mapping


def build_normalized_frame(
    raw_df: pd.DataFrame,
    header_row_index: int,
    alias_map: dict[str, str],
    required_columns: list[str],
) -> pd.DataFrame:
    header_values = [to_text(value) for value in raw_df.iloc[header_row_index].tolist()]
    body_df = raw_df.iloc[header_row_index + 1 :].copy()
    body_df.columns = header_values
    body_df = body_df.dropna(how="all")
    rename_map = {
        header: alias_map[normalize_alias(header)]
        for header in header_values
        if normalize_alias(header) in alias_map
    }
    normalized_df = body_df.rename(columns=rename_map)
    result = pd.DataFrame()
    for column in required_columns:
        if column in normalized_df.columns:
            result[column] = normalized_df[column].map(to_text)
        else:
            result[column] = ""

    if result.replace("", pd.NA).dropna(how="all").empty:
        raise ValueError("预处理后没有可导入的数据行")
    return result


def build_normalized_frame_from_mapping(
    raw_df: pd.DataFrame,
    header_row_index: int,
    column_mapping: dict[str, str],
    required_columns: list[str],
) -> pd.DataFrame:
    header_values = [to_text(value) for value in raw_df.iloc[header_row_index].tolist()]
    body_df = raw_df.iloc[header_row_index + 1 :].copy()
    body_df.columns = header_values
    body_df = body_df.dropna(how="all")
    rename_map = {source: target for source, target in column_mapping.items() if source in body_df.columns}
    normalized_df = body_df.rename(columns=rename_map)
    result = pd.DataFrame()
    for column in required_columns:
        if column in normalized_df.columns:
            result[column] = normalized_df[column].map(to_text)
        else:
            result[column] = ""

    if result.replace("", pd.NA).dropna(how="all").empty:
        raise ValueError("AI 预处理后没有可导入的数据行")
    return result


def normalize_platform_file_with_ai_legacy(
    platform: str,
    file_path: Path,
    preprocessed_dir: Path,
    runtime_config: AIImportRuntimeConfig,
) -> ImportPreprocessResult:
    workbook = load_source_workbook(file_path)
    decision = get_ai_preprocess_decision(
        platform,
        build_workbook_preview(workbook, runtime_config),
        runtime_config,
    )
    if decision.status != "importable":
        raise ValueError(decision.detail_message or decision.summary or "AI 判断该文件无法导入")
    if not decision.sheets:
        raise ValueError("AI 未返回可用的工作表映射")

    preprocessed_dir.mkdir(parents=True, exist_ok=True)
    output_path = preprocessed_dir / f"{file_path.stem}__ai_normalized.xlsx"
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet in decision.sheets:
            if sheet.sheet_name not in workbook:
                raise ValueError(f"AI 返回了不存在的工作表：{sheet.sheet_name}")
            raw_df = workbook[sheet.sheet_name]
            required_columns = get_required_columns_by_template(sheet.template)
            normalized_frame = build_normalized_frame_from_mapping(
                raw_df=raw_df,
                header_row_index=sheet.header_row_index,
                column_mapping=sheet.column_mapping,
                required_columns=required_columns,
            )
            normalized_frame.to_excel(writer, index=False, sheet_name=sheet.template[:31])

    return ImportPreprocessResult(
        status="importable",
        summary=decision.summary or "文件已通过 AI 预处理为可导入格式",
        detail_message=decision.detail_message or "AI 已完成字段映射与标准化处理。",
        normalized_file_path=str(output_path),
        transformed=True,
    )


def normalize_platform_file_with_ai(
    platform: str,
    file_path: Path,
    preprocessed_dir: Path,
    runtime_config: AIImportRuntimeConfig,
) -> ImportPreprocessResult:
    workbook = load_source_workbook(file_path)
    workbook_preview = build_workbook_preview(workbook, runtime_config)
    operation_id = create_ai_operation_id()
    validation_feedback: dict[str, Any] | None = None
    last_error: Exception | None = None
    last_decision: AIPreprocessDecision | None = None

    for attempt_index in range(AI_PREPROCESS_MAX_ATTEMPTS):
        decision = request_ai_preprocess_decision(
            platform=platform,
            workbook_preview=workbook_preview,
            runtime_config=runtime_config,
            validation_feedback=validation_feedback,
            operation_id=operation_id,
            attempt=attempt_index + 1,
            request_ref_type="import_file",
            request_ref_id=str(file_path),
        )
        last_decision = decision
        try:
            result = write_ai_normalized_workbook(
                file_path=file_path,
                preprocessed_dir=preprocessed_dir,
                workbook=workbook,
                decision=decision,
                retry_count=attempt_index,
            )
            update_ai_usage_acceptance(
                operation_id,
                attempt=attempt_index + 1,
                is_accepted=True,
                output_summary=result.summary,
            )
            return result
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            update_ai_usage_acceptance(
                operation_id,
                attempt=attempt_index + 1,
                is_accepted=False,
                output_summary=str(exc),
            )
            if attempt_index >= AI_PREPROCESS_MAX_ATTEMPTS - 1:
                break
            validation_feedback = build_ai_validation_feedback(decision, exc)

    if last_error:
        message = str(last_error)
        if last_decision and (last_decision.detail_message or last_decision.summary):
            message = f"{last_decision.detail_message or last_decision.summary}\n{message}"
        raise ValueError(message)
    raise ValueError("AI 未返回可用于订单文件解析的结果")


def request_ai_preprocess_decision(
    *,
    platform: str,
    workbook_preview: dict[str, Any],
    runtime_config: AIImportRuntimeConfig,
    validation_feedback: dict[str, Any] | None = None,
    operation_id: str | None = None,
    attempt: int = 1,
    request_ref_type: str | None = None,
    request_ref_id: str | int | None = None,
) -> AIPreprocessDecision:
    parameters = inspect.signature(get_ai_preprocess_decision).parameters
    supports_kwargs = any(parameter.kind == inspect.Parameter.VAR_KEYWORD for parameter in parameters.values())
    if supports_kwargs or "request_ref_id" in parameters:
        return get_ai_preprocess_decision(
            platform,
            workbook_preview,
            runtime_config,
            validation_feedback,
            operation_id=operation_id,
            attempt=attempt,
            request_ref_type=request_ref_type,
            request_ref_id=request_ref_id,
        )
    if supports_kwargs or "validation_feedback" in parameters:
        return get_ai_preprocess_decision(platform, workbook_preview, runtime_config, validation_feedback)
    if validation_feedback is not None:
        raise ValueError("AI 订单解析函数不支持接收系统校验反馈，无法执行纠错重试")
    return get_ai_preprocess_decision(platform, workbook_preview, runtime_config)


def write_ai_normalized_workbook(
    *,
    file_path: Path,
    preprocessed_dir: Path,
    workbook: dict[str, pd.DataFrame],
    decision: AIPreprocessDecision,
    retry_count: int,
) -> ImportPreprocessResult:
    if decision.status != "importable":
        raise ValueError(decision.detail_message or decision.summary or "AI 判断该文件无法导入")
    if not decision.sheets:
        raise ValueError("AI 未返回可用的工作表映射")

    preprocessed_dir.mkdir(parents=True, exist_ok=True)
    output_path = preprocessed_dir / f"{file_path.stem}__ai_normalized.xlsx"
    quality_notes: list[str] = []
    sheets_to_write: list[tuple[str, pd.DataFrame]] = []
    for sheet in decision.sheets:
        raw_df, required_columns = validate_ai_sheet_decision(sheet, workbook)
        normalized_frame = build_normalized_frame_from_mapping(
            raw_df=raw_df,
            header_row_index=sheet.header_row_index,
            column_mapping=sheet.column_mapping,
            required_columns=required_columns,
        )
        quality_report = evaluate_normalized_frame_quality(normalized_frame, required_columns)
        quality_notes.append(format_quality_report(sheet, quality_report))
        sheets_to_write.append((sheet.template[:31], normalized_frame))

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, normalized_frame in sheets_to_write:
            normalized_frame.to_excel(writer, index=False, sheet_name=sheet_name)

    detail_lines = [decision.detail_message or "AI 已完成字段映射与标准化处理。"]
    detail_lines.extend(quality_notes)
    if retry_count:
        detail_lines.append(f"AI skill 已根据系统校验反馈完成 {retry_count} 次纠错重试。")

    return ImportPreprocessResult(
        status="importable",
        summary=decision.summary or "文件已通过 AI 预处理为可导入格式",
        detail_message="\n".join(line for line in detail_lines if line),
        normalized_file_path=str(output_path),
        transformed=True,
    )


def validate_ai_sheet_decision(
    sheet: AISheetDecision,
    workbook: dict[str, pd.DataFrame],
) -> tuple[pd.DataFrame, list[str]]:
    if sheet.sheet_name not in workbook:
        raise ValueError(f"AI 返回了不存在的工作表：{sheet.sheet_name}")
    raw_df = workbook[sheet.sheet_name]
    if sheet.header_row_index < 0 or sheet.header_row_index >= len(raw_df.index):
        raise ValueError(f"AI 返回的表头行超出工作表范围：{sheet.sheet_name} / {sheet.header_row_index}")
    required_columns = get_required_columns_by_template(sheet.template)
    validate_ai_column_mapping(sheet, raw_df, required_columns)
    return raw_df, required_columns


def validate_ai_column_mapping(
    sheet: AISheetDecision,
    raw_df: pd.DataFrame,
    required_columns: list[str],
) -> None:
    header_values = [to_text(value) for value in raw_df.iloc[sheet.header_row_index].tolist()]
    available_headers = {value for value in header_values if value}
    missing_sources = [source for source in sheet.column_mapping if source not in available_headers]
    if missing_sources:
        raise ValueError(f"AI 映射了源文件不存在的表头：{', '.join(missing_sources)}")

    unknown_targets = sorted({target for target in sheet.column_mapping.values() if target not in required_columns})
    if unknown_targets:
        raise ValueError(f"AI 映射了非当前模板字段：{', '.join(unknown_targets)}")

    target_to_sources: dict[str, list[str]] = {}
    for source, target in sheet.column_mapping.items():
        target_to_sources.setdefault(target, []).append(source)
    duplicated_targets = {target: sources for target, sources in target_to_sources.items() if len(sources) > 1}
    if duplicated_targets:
        details = "; ".join(f"{target}: {', '.join(sources)}" for target, sources in duplicated_targets.items())
        raise ValueError(f"AI 字段映射存在重复目标字段：{details}")

    mapped_targets = set(sheet.column_mapping.values())
    missing_required = [column for column in required_columns if column not in mapped_targets]
    if missing_required:
        raise ValueError(f"AI 字段映射缺少必填字段：{', '.join(missing_required)}")

    validate_ai_field_evidence(sheet, header_values, required_columns)


def validate_ai_field_evidence(
    sheet: AISheetDecision,
    header_values: list[str],
    required_columns: list[str],
) -> None:
    if not sheet.field_evidence:
        return
    header_positions = {header: index for index, header in enumerate(header_values) if header}
    missing_evidence = [target for target in required_columns if target not in sheet.field_evidence]
    if missing_evidence:
        raise ValueError(f"AI 字段证据缺少必填字段：{', '.join(missing_evidence)}")
    for target, evidence in sheet.field_evidence.items():
        if target not in required_columns:
            raise ValueError(f"AI 字段证据包含非当前模板字段：{target}")
        if not isinstance(evidence, dict):
            raise ValueError(f"AI 字段证据格式无效：{target}")
        source_header = to_text(evidence.get("source_header"))
        if source_header and source_header not in sheet.column_mapping:
            raise ValueError(f"AI 字段证据引用了未映射的源表头：{source_header}")
        if source_header and header_positions.get(source_header) is not None:
            column_index = evidence.get("column_index")
            if column_index is not None and int(column_index) != header_positions[source_header]:
                raise ValueError(f"AI 字段证据列号与源表头不一致：{source_header}")


def evaluate_normalized_frame_quality(
    normalized_frame: pd.DataFrame,
    required_columns: list[str],
) -> dict[str, Any]:
    data_frame = normalized_frame.replace("", pd.NA).dropna(how="all")
    row_count = int(len(data_frame.index))
    if row_count == 0:
        raise ValueError("AI 标准化后没有可导入的数据行")

    column_rates = {
        column: calculate_non_empty_rate(data_frame[column]) if column in data_frame.columns else 0.0
        for column in required_columns
    }
    critical_columns = get_quality_critical_columns(required_columns)
    missing_critical = [column for column in critical_columns if column_rates.get(column, 0.0) <= 0.0]
    if missing_critical:
        raise ValueError(f"AI 标准化后的关键字段没有有效值：{', '.join(missing_critical)}")

    weak_columns = [
        column
        for column in critical_columns
        if row_count >= 3 and 0.0 < column_rates.get(column, 0.0) < 0.5
    ]
    if weak_columns:
        raise ValueError(f"AI 标准化后的关键字段有效值比例过低：{', '.join(weak_columns)}")

    average_required_rate = sum(column_rates.values()) / max(len(required_columns), 1)
    if row_count >= 3 and average_required_rate < 0.35:
        raise ValueError(f"AI 标准化后的必填字段平均有效率过低：{average_required_rate:.0%}")

    return {
        "row_count": row_count,
        "column_rates": column_rates,
        "average_required_rate": average_required_rate,
    }


def calculate_non_empty_rate(series: pd.Series) -> float:
    values = series.map(to_text)
    if len(values.index) == 0:
        return 0.0
    non_empty_count = int((values != "").sum())
    return non_empty_count / len(values.index)


def get_quality_critical_columns(required_columns: list[str]) -> list[str]:
    if required_columns == KKDAY_REQUIRED_COLUMNS:
        return [required_columns[0], required_columns[2], required_columns[4]]
    if required_columns == KLOOK_REQUIRED_COLUMNS:
        return [required_columns[2], required_columns[1], required_columns[3]]
    if required_columns == REZIO_SALES_REQUIRED_COLUMNS:
        return [required_columns[2], required_columns[1], required_columns[4]]
    if required_columns == REZIO_TRAVELLER_REQUIRED_COLUMNS:
        return [required_columns[2], required_columns[1], required_columns[4], required_columns[6]]
    return required_columns[: min(3, len(required_columns))]


def format_quality_report(sheet: AISheetDecision, quality_report: dict[str, Any]) -> str:
    return (
        f"AI 质量校验：{sheet.sheet_name}/{sheet.template} "
        f"有效数据 {quality_report['row_count']} 行，"
        f"必填字段平均有效率 {quality_report['average_required_rate']:.0%}。"
    )


def build_ai_validation_feedback(decision: AIPreprocessDecision, error: Exception) -> dict[str, Any]:
    return {
        "previous_status": decision.status,
        "previous_summary": decision.summary,
        "previous_sheets": [
            {
                "sheet_name": sheet.sheet_name,
                "template": sheet.template,
                "header_row_index": sheet.header_row_index,
                "column_mapping": sheet.column_mapping,
                "field_evidence": sheet.field_evidence,
                "confidence": sheet.confidence,
            }
            for sheet in decision.sheets
        ],
        "validation_error": str(error),
        "instruction": "只修正工作表、表头行、字段映射和字段证据，不要编造源文件中不存在的列。",
    }


def get_required_columns_by_template(template: str) -> list[str]:
    normalized_template = template.strip().lower()
    if normalized_template == "kkday":
        return KKDAY_REQUIRED_COLUMNS
    if normalized_template == "klook":
        return KLOOK_REQUIRED_COLUMNS
    if normalized_template == "rezio_sales":
        return REZIO_SALES_REQUIRED_COLUMNS
    if normalized_template == "rezio_traveller":
        return REZIO_TRAVELLER_REQUIRED_COLUMNS
    raise ValueError(f"AI 返回了未知模板：{template}")


def format_mapping_notes(mapped_columns: dict[str, str], required_columns: list[str], *, prefix: str | None = None) -> str:
    mapped_targets = sorted(set(mapped_columns.values()))
    missing_columns = [column for column in required_columns if column not in mapped_targets]
    lines: list[str] = []
    if prefix:
        lines.append(prefix)
    if mapped_columns:
        lines.append("已识别字段映射：")
        lines.extend(f"- {source} -> {target}" for source, target in mapped_columns.items())
    if missing_columns:
        lines.append(f"仍缺少字段：{', '.join(missing_columns)}")
    return "\n".join(lines)


def normalize_alias(value: str) -> str:
    return re.sub(r"[\s_\-:/()（）【】\[\].]+", "", str(value or "")).lower()


def build_alias_map(pairs: list[tuple[str, str]]) -> dict[str, str]:
    return {normalize_alias(source): target for source, target in pairs}


KKDAY_ALIAS_MAP = build_alias_map(
    [
        ("order no", KKDAY_REQUIRED_COLUMNS[0]),
        ("order id", KKDAY_REQUIRED_COLUMNS[0]),
        ("order number", KKDAY_REQUIRED_COLUMNS[0]),
        ("订单编号", KKDAY_REQUIRED_COLUMNS[0]),
        ("訂單編號", KKDAY_REQUIRED_COLUMNS[0]),
        ("status", KKDAY_REQUIRED_COLUMNS[1]),
        ("order status", KKDAY_REQUIRED_COLUMNS[1]),
        ("订单状态", KKDAY_REQUIRED_COLUMNS[1]),
        ("訂單狀態", KKDAY_REQUIRED_COLUMNS[1]),
        ("departure date", KKDAY_REQUIRED_COLUMNS[2]),
        ("travel date", KKDAY_REQUIRED_COLUMNS[2]),
        ("出发日期", KKDAY_REQUIRED_COLUMNS[2]),
        ("出發日期", KKDAY_REQUIRED_COLUMNS[2]),
        ("booking date", KKDAY_REQUIRED_COLUMNS[3]),
        ("booked at", KKDAY_REQUIRED_COLUMNS[3]),
        ("订购日期", KKDAY_REQUIRED_COLUMNS[3]),
        ("訂購日期", KKDAY_REQUIRED_COLUMNS[3]),
        ("product name", KKDAY_REQUIRED_COLUMNS[4]),
        ("activity name", KKDAY_REQUIRED_COLUMNS[4]),
        ("商品名称", KKDAY_REQUIRED_COLUMNS[4]),
        ("商品名稱", KKDAY_REQUIRED_COLUMNS[4]),
        ("quantity", KKDAY_REQUIRED_COLUMNS[5]),
        ("qty", KKDAY_REQUIRED_COLUMNS[5]),
        ("passengers", KKDAY_REQUIRED_COLUMNS[5]),
        ("人数", KKDAY_REQUIRED_COLUMNS[5]),
        ("數量", KKDAY_REQUIRED_COLUMNS[5]),
    ]
)

KLOOK_ALIAS_MAP = build_alias_map(
    [
        ("booking time", KLOOK_REQUIRED_COLUMNS[0]),
        ("order time", KLOOK_REQUIRED_COLUMNS[0]),
        ("booking date", KLOOK_REQUIRED_COLUMNS[0]),
        ("订票时间", KLOOK_REQUIRED_COLUMNS[0]),
        ("訂票時間", KLOOK_REQUIRED_COLUMNS[0]),
        ("usage time", KLOOK_REQUIRED_COLUMNS[1]),
        ("use date", KLOOK_REQUIRED_COLUMNS[1]),
        ("travel date", KLOOK_REQUIRED_COLUMNS[1]),
        ("使用时间", KLOOK_REQUIRED_COLUMNS[1]),
        ("使用時間", KLOOK_REQUIRED_COLUMNS[1]),
        ("order no", KLOOK_REQUIRED_COLUMNS[2]),
        ("order id", KLOOK_REQUIRED_COLUMNS[2]),
        ("order number", KLOOK_REQUIRED_COLUMNS[2]),
        ("订单编号", KLOOK_REQUIRED_COLUMNS[2]),
        ("訂單編號", KLOOK_REQUIRED_COLUMNS[2]),
        ("activity name", KLOOK_REQUIRED_COLUMNS[3]),
        ("product name", KLOOK_REQUIRED_COLUMNS[3]),
        ("活动名称", KLOOK_REQUIRED_COLUMNS[3]),
        ("活動名稱", KLOOK_REQUIRED_COLUMNS[3]),
        ("package name", KLOOK_REQUIRED_COLUMNS[4]),
        ("option name", KLOOK_REQUIRED_COLUMNS[4]),
        ("package option", KLOOK_REQUIRED_COLUMNS[4]),
        ("方案名称", KLOOK_REQUIRED_COLUMNS[4]),
        ("方案名稱", KLOOK_REQUIRED_COLUMNS[4]),
        ("participant name", KLOOK_REQUIRED_COLUMNS[5]),
        ("booker name", KLOOK_REQUIRED_COLUMNS[5]),
        ("customer name", KLOOK_REQUIRED_COLUMNS[5]),
        ("预订人姓名", KLOOK_REQUIRED_COLUMNS[5]),
        ("預訂人姓名", KLOOK_REQUIRED_COLUMNS[5]),
        ("status", KLOOK_REQUIRED_COLUMNS[6]),
        ("order status", KLOOK_REQUIRED_COLUMNS[6]),
        ("订单状态", KLOOK_REQUIRED_COLUMNS[6]),
        ("訂單狀態", KLOOK_REQUIRED_COLUMNS[6]),
    ]
)

REZIO_SALES_ALIAS_MAP = build_alias_map(
    [
        ("order time", REZIO_SALES_REQUIRED_COLUMNS[0]),
        ("booking time", REZIO_SALES_REQUIRED_COLUMNS[0]),
        ("下订时间", REZIO_SALES_REQUIRED_COLUMNS[0]),
        ("下訂時間", REZIO_SALES_REQUIRED_COLUMNS[0]),
        ("departure time", REZIO_SALES_REQUIRED_COLUMNS[1]),
        ("travel time", REZIO_SALES_REQUIRED_COLUMNS[1]),
        ("出发时间", REZIO_SALES_REQUIRED_COLUMNS[1]),
        ("出發時間", REZIO_SALES_REQUIRED_COLUMNS[1]),
        ("order no", REZIO_SALES_REQUIRED_COLUMNS[2]),
        ("order id", REZIO_SALES_REQUIRED_COLUMNS[2]),
        ("订单编号", REZIO_SALES_REQUIRED_COLUMNS[2]),
        ("訂單編號", REZIO_SALES_REQUIRED_COLUMNS[2]),
        ("status", REZIO_SALES_REQUIRED_COLUMNS[3]),
        ("order status", REZIO_SALES_REQUIRED_COLUMNS[3]),
        ("订单状态", REZIO_SALES_REQUIRED_COLUMNS[3]),
        ("訂單狀態", REZIO_SALES_REQUIRED_COLUMNS[3]),
        ("trip name", REZIO_SALES_REQUIRED_COLUMNS[4]),
        ("product name", REZIO_SALES_REQUIRED_COLUMNS[4]),
        ("行程名称", REZIO_SALES_REQUIRED_COLUMNS[4]),
        ("行程名稱", REZIO_SALES_REQUIRED_COLUMNS[4]),
        ("package name", REZIO_SALES_REQUIRED_COLUMNS[5]),
        ("option name", REZIO_SALES_REQUIRED_COLUMNS[5]),
        ("套票选项", REZIO_SALES_REQUIRED_COLUMNS[5]),
        ("套票選項", REZIO_SALES_REQUIRED_COLUMNS[5]),
    ]
)

REZIO_TRAVELLER_ALIAS_MAP = build_alias_map(
    [
        ("order time", REZIO_TRAVELLER_REQUIRED_COLUMNS[0]),
        ("booking time", REZIO_TRAVELLER_REQUIRED_COLUMNS[0]),
        ("下订时间", REZIO_TRAVELLER_REQUIRED_COLUMNS[0]),
        ("下訂時間", REZIO_TRAVELLER_REQUIRED_COLUMNS[0]),
        ("departure time", REZIO_TRAVELLER_REQUIRED_COLUMNS[1]),
        ("travel time", REZIO_TRAVELLER_REQUIRED_COLUMNS[1]),
        ("出发时间", REZIO_TRAVELLER_REQUIRED_COLUMNS[1]),
        ("出發時間", REZIO_TRAVELLER_REQUIRED_COLUMNS[1]),
        ("order no", REZIO_TRAVELLER_REQUIRED_COLUMNS[2]),
        ("order id", REZIO_TRAVELLER_REQUIRED_COLUMNS[2]),
        ("订单编号", REZIO_TRAVELLER_REQUIRED_COLUMNS[2]),
        ("訂單編號", REZIO_TRAVELLER_REQUIRED_COLUMNS[2]),
        ("status", REZIO_TRAVELLER_REQUIRED_COLUMNS[3]),
        ("order status", REZIO_TRAVELLER_REQUIRED_COLUMNS[3]),
        ("订单状态", REZIO_TRAVELLER_REQUIRED_COLUMNS[3]),
        ("訂單狀態", REZIO_TRAVELLER_REQUIRED_COLUMNS[3]),
        ("trip name", REZIO_TRAVELLER_REQUIRED_COLUMNS[4]),
        ("product name", REZIO_TRAVELLER_REQUIRED_COLUMNS[4]),
        ("行程名称", REZIO_TRAVELLER_REQUIRED_COLUMNS[4]),
        ("行程名稱", REZIO_TRAVELLER_REQUIRED_COLUMNS[4]),
        ("package name", REZIO_TRAVELLER_REQUIRED_COLUMNS[5]),
        ("option name", REZIO_TRAVELLER_REQUIRED_COLUMNS[5]),
        ("套票选项", REZIO_TRAVELLER_REQUIRED_COLUMNS[5]),
        ("套票選項", REZIO_TRAVELLER_REQUIRED_COLUMNS[5]),
        ("traveller", REZIO_TRAVELLER_REQUIRED_COLUMNS[6]),
        ("traveler", REZIO_TRAVELLER_REQUIRED_COLUMNS[6]),
        ("旅客", REZIO_TRAVELLER_REQUIRED_COLUMNS[6]),
    ]
)
