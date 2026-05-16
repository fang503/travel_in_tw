from __future__ import annotations

import contextvars
import json
import logging
import logging.config
from pathlib import Path
from uuid import uuid4

from app.core.config import settings

REQUEST_ID_CTX: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="-")
JOB_RUN_ID_CTX: contextvars.ContextVar[str] = contextvars.ContextVar("job_run_id", default="-")
_LOGGING_CONFIGURED = False

STANDARD_LOG_RECORD_FIELDS = {
    "args",
    "asctime",
    "created",
    "exc_info",
    "exc_text",
    "filename",
    "funcName",
    "levelname",
    "levelno",
    "lineno",
    "module",
    "msecs",
    "message",
    "msg",
    "name",
    "pathname",
    "process",
    "processName",
    "relativeCreated",
    "stack_info",
    "thread",
    "threadName",
    "job_run_id",
    "request_id",
}


class RequestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = get_request_id()
        if not hasattr(record, "job_run_id"):
            record.job_run_id = get_job_run_id()
        return True


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
            "job_run_id": getattr(record, "job_run_id", "-"),
            "service": settings.app_name,
            "environment": settings.environment,
        }
        payload.update(extract_extra_fields(record))
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = self.formatStack(record.stack_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


class TextLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        base_message = super().format(record)
        extra_fields = extract_extra_fields(record)
        if extra_fields:
            serialized = " ".join(f"{key}={value}" for key, value in extra_fields.items())
            return f"{base_message} {serialized}"
        return base_message


def extract_extra_fields(record: logging.LogRecord) -> dict[str, object]:
    extras: dict[str, object] = {}
    for key, value in record.__dict__.items():
        if key.startswith("_") or key in STANDARD_LOG_RECORD_FIELDS:
            continue
        extras[key] = value
    return extras


def generate_request_id() -> str:
    return uuid4().hex


def get_request_id() -> str:
    return REQUEST_ID_CTX.get()


def get_job_run_id() -> str:
    return JOB_RUN_ID_CTX.get()


def bind_request_id(request_id: str) -> contextvars.Token[str]:
    return REQUEST_ID_CTX.set(request_id)


def bind_job_run_id(job_run_id: str) -> contextvars.Token[str]:
    return JOB_RUN_ID_CTX.set(job_run_id)


def reset_request_id(token: contextvars.Token[str]) -> None:
    REQUEST_ID_CTX.reset(token)


def reset_job_run_id(token: contextvars.Token[str]) -> None:
    JOB_RUN_ID_CTX.reset(token)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def setup_logging(*, force: bool = False) -> None:
    global _LOGGING_CONFIGURED
    if _LOGGING_CONFIGURED and not force:
        return

    log_dir = Path(settings.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)

    formatter_name = "json" if settings.log_format.lower() == "json" else "text"
    formatter_class = "app.core.logging.JsonLogFormatter" if formatter_name == "json" else "app.core.logging.TextLogFormatter"
    max_bytes = max(settings.log_rotate_mb, 1) * 1024 * 1024

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {
                "request_context": {
                    "()": "app.core.logging.RequestContextFilter",
                }
            },
            "formatters": {
                "text": {
                    "()": formatter_class,
                    "format": "%(asctime)s %(levelname)s [%(name)s] [request_id=%(request_id)s] [job_run_id=%(job_run_id)s] %(message)s",
                    "datefmt": "%Y-%m-%d %H:%M:%S",
                },
                "json": {
                    "()": formatter_class,
                    "datefmt": "%Y-%m-%dT%H:%M:%S%z",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": settings.log_level.upper(),
                    "formatter": formatter_name,
                    "filters": ["request_context"],
                },
                "app_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": settings.log_level.upper(),
                    "formatter": formatter_name,
                    "filters": ["request_context"],
                    "filename": str(log_dir / "app.log"),
                    "maxBytes": max_bytes,
                    "backupCount": settings.log_backup_count,
                    "encoding": "utf-8",
                },
                "error_file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "level": "ERROR",
                    "formatter": formatter_name,
                    "filters": ["request_context"],
                    "filename": str(log_dir / "error.log"),
                    "maxBytes": max_bytes,
                    "backupCount": settings.log_backup_count,
                    "encoding": "utf-8",
                },
            },
            "root": {
                "level": settings.log_level.upper(),
                "handlers": ["console", "app_file", "error_file"],
            },
            "loggers": {
                "uvicorn": {"level": settings.log_level.upper(), "propagate": True},
                "uvicorn.error": {"level": settings.log_level.upper(), "propagate": True},
                "uvicorn.access": {
                    "level": settings.log_level.upper() if settings.access_log_enabled else "WARNING",
                    "propagate": settings.access_log_enabled,
                },
                "apscheduler": {"level": settings.log_level.upper(), "propagate": True},
                "sqlalchemy.engine": {"level": "WARNING", "propagate": True},
            },
        }
    )
    logging.captureWarnings(True)
    _LOGGING_CONFIGURED = True
