from __future__ import annotations

from time import perf_counter

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

HTTP_REQUEST_TOTAL = Counter(
    "travel_order_http_requests_total",
    "Total HTTP requests handled by the backend.",
    ["method", "path", "status_code"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "travel_order_http_request_duration_seconds",
    "HTTP request duration in seconds.",
    ["method", "path", "status_code"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
SCHEDULER_JOB_TOTAL = Counter(
    "travel_order_scheduler_jobs_total",
    "Total scheduler jobs by job name and status.",
    ["job_name", "status"],
)


def now_seconds() -> float:
    return perf_counter()


def observe_http_request(method: str, path: str, status_code: int, duration_seconds: float) -> None:
    labels = {
        "method": method,
        "path": path,
        "status_code": str(status_code),
    }
    HTTP_REQUEST_TOTAL.labels(**labels).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(**labels).observe(duration_seconds)


def record_scheduler_job(job_name: str, status: str) -> None:
    SCHEDULER_JOB_TOTAL.labels(job_name=job_name, status=status).inc()


def render_metrics() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
