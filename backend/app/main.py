from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from app.api.routes import router
from app.core.config import settings
from app.core.logging import bind_request_id, generate_request_id, get_logger, reset_request_id, setup_logging
from app.core.metrics import now_seconds, observe_http_request, render_metrics
from app.db.base import Base
from app.db.schema import ensure_compatible_schema
from app.db.session import SessionLocal, engine
from app.services.scheduler import start_scheduler, stop_scheduler
from app.services.sync_service import bootstrap_defaults

setup_logging()
logger = get_logger(__name__)


def get_observable_path(request: Request) -> str:
    route = request.scope.get("route")
    return getattr(route, "path", request.url.path)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("application.starting")
    Base.metadata.create_all(bind=engine)
    ensure_compatible_schema(engine)
    with SessionLocal() as db:
        bootstrap_defaults(db)
    start_scheduler()
    logger.info("application.started")
    try:
        yield
    finally:
        stop_scheduler()
        logger.info("application.stopped")


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[item.strip() for item in settings.cors_origins.split(",") if item.strip()],
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix=settings.api_prefix)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or generate_request_id()
    request.state.request_id = request_id
    token = bind_request_id(request_id)
    started_at = now_seconds()
    response = None
    status_code = 500
    logger.info(
        "request.started",
        extra={
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else None,
        },
    )
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        status_code = response.status_code
        return response
    except Exception:
        logger.exception(
            "request.failed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
            },
        )
        raise
    finally:
        duration_seconds = now_seconds() - started_at
        duration_ms = round(duration_seconds * 1000, 2)
        logger.info(
            "request.completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "route": get_observable_path(request),
                "status_code": status_code,
                "duration_ms": duration_ms,
            },
        )
        observe_http_request(request.method, get_observable_path(request), status_code, duration_seconds)
        reset_request_id(token)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    request_id = getattr(request.state, "request_id", generate_request_id())
    logger.warning(
        "http_exception",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": exc.status_code,
            "detail": exc.detail,
        },
    )
    payload = exc.detail if isinstance(exc.detail, dict) else {"detail": exc.detail}
    payload["request_id"] = request_id
    return JSONResponse(status_code=exc.status_code, content=payload, headers={"X-Request-ID": request_id})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    request_id = getattr(request.state, "request_id", generate_request_id())
    logger.warning(
        "request_validation_failed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "errors": exc.errors(),
        },
    )
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "request_id": request_id},
        headers={"X-Request-ID": request_id},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", generate_request_id())
    logger.exception(
        "unhandled_exception",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "exception_type": exc.__class__.__name__,
        },
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
        headers={"X-Request-ID": request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    content, media_type = render_metrics()
    return Response(content=content, media_type=media_type)
