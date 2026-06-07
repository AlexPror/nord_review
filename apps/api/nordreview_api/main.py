from contextlib import asynccontextmanager
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from dotenv import load_dotenv

from nordreview_api.config import _API_ROOT, _REPO_ROOT, get_settings, validate_production_secrets
from nordreview_api.db import create_engine, create_session_factory, init_db
from nordreview_api.errors import ApiError, api_error_handler, request_id_from
from nordreview_api.logging_setup import get_logger, setup_logging
from nordreview_api.routers import health
from nordreview_api.routers import admin as admin_router
from nordreview_api.routers import documents as documents_router
from nordreview_api.routers import nav as nav_router
from nordreview_api.routers import yadisk as yadisk_router
from nordreview_api.services.tokens import ensure_demo_token, import_project_from_disk
from sqlalchemy import select
from nordreview_api.models import NavToken

log = get_logger("main")


async def _maybe_auto_import_disk(settings, session_factory) -> None:
    if not settings.auto_import_disk_on_startup:
        log.debug("Auto-import disabled")
        return
    if not settings.yandex_disk_public_url.strip() or not settings.yandex_disk_project_path.strip():
        log.debug("Auto-import skipped: Yandex Disk paths not configured")
        return
    async with session_factory() as session:
        await ensure_demo_token(session, settings)
        r = await session.execute(
            select(NavToken).where(NavToken.project_code == settings.yandex_disk_project_code.strip())
        )
        if r.scalars().first():
            log.info("Auto-import skipped: project %s already in DB", settings.yandex_disk_project_code)
            return
        try:
            result = await import_project_from_disk(
                session,
                public_url=settings.yandex_disk_public_url.strip(),
                project_path=settings.yandex_disk_project_path.strip(),
                project_code=settings.yandex_disk_project_code.strip(),
                project_name=settings.yandex_disk_project_name.strip(),
                replace_existing=False,
            )
            log.info(
                "Auto-import done: created=%s total_pdfs=%s modules=%s",
                result.get("created"),
                result.get("total_pdfs"),
                result.get("modules"),
            )
        except Exception:
            log.exception("Auto-import from Yandex Disk failed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(_REPO_ROOT / ".env", encoding="utf-8", override=True)
    load_dotenv(_API_ROOT / ".env", encoding="utf-8", override=True)
    get_settings.cache_clear()
    settings = get_settings()
    setup_logging(settings)
    validate_production_secrets(settings)

    data_dir = _API_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    engine = create_engine(settings)
    await init_db(engine)
    session_factory = create_session_factory(engine)
    app.state.db_engine = engine
    app.state.session_factory = session_factory

    log.info("NordReview API starting (env=%s)", settings.env)
    await _maybe_auto_import_disk(settings, session_factory)

    yield
    log.info("NordReview API shutdown")
    await engine.dispose()


app = FastAPI(
    title="NordReview API",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs" if get_settings().env != "production" else None,
    redoc_url=None,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def attach_request_id(request: Request, call_next):
    rid = request_id_from(request)
    t0 = time.perf_counter()
    log.debug("%s %s start", request.method, request.url.path)
    try:
        response = await call_next(request)
    except Exception:
        ms = (time.perf_counter() - t0) * 1000
        log.exception("%s %s → 500 (%.0f ms, %s)", request.method, request.url.path, ms, rid)
        raise
    ms = (time.perf_counter() - t0) * 1000
    if response.status_code >= 500:
        log.error(
            "%s %s → %s (%.0f ms, %s)",
            request.method,
            request.url.path,
            response.status_code,
            ms,
            rid,
        )
    elif response.status_code >= 400:
        log.warning(
            "%s %s → %s (%.0f ms, %s)",
            request.method,
            request.url.path,
            response.status_code,
            ms,
            rid,
        )
    else:
        log.info(
            "%s %s → %s (%.0f ms, %s)",
            request.method,
            request.url.path,
            response.status_code,
            ms,
            rid,
        )
    response.headers["X-Request-Id"] = rid
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


app.add_exception_handler(ApiError, api_error_handler)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    rid = request_id_from(request)
    log.exception("Unhandled error %s %s (%s)", request.method, request.url.path, rid)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Внутренняя ошибка сервера. Сообщите в IT с указанием requestId.",
                "requestId": rid,
            }
        },
        headers={"X-Request-Id": rid},
    )


app.include_router(health.router)
app.include_router(nav_router.router)
app.include_router(documents_router.router)
app.include_router(yadisk_router.router)
app.include_router(admin_router.router)


@app.get("/api")
async def api_root() -> dict[str, str]:
    return {"message": "Hello NordReview", "docs": "/api/docs"}
