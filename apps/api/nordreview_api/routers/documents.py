from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from nordreview_api.config import Settings, get_settings
from nordreview_api.db import get_session
from nordreview_api.errors import ApiError
from nordreview_api.logging_setup import get_logger
from nordreview_api.services.disk_scan import download_public_file
from nordreview_api.services.tokens import get_token_by_value

router = APIRouter(prefix="/api/doc", tags=["documents"])
log = get_logger("documents")

MAX_PDF_BYTES = 50 * 1024 * 1024  # SECURITY.md §2.3


async def _serve_demo_pdf(settings: Settings) -> Response:
    pdf_path: Path = settings.demo_pdf_file
    if not pdf_path.is_file():
        raise ApiError(
            "PDF_UNAVAILABLE",
            "Демо-чертёж временно недоступен. Сообщите в IT с указанием requestId.",
            status_code=503,
        )
    data = pdf_path.read_bytes()
    if len(data) > MAX_PDF_BYTES:
        raise ApiError(
            "PDF_TOO_LARGE",
            "Чертёж слишком большой для телефона. Обратитесь к инженеру.",
            status_code=413,
        )
    return Response(
        content=data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'inline; filename="nordreview-demo.pdf"',
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/{token}/pdf")
async def get_pdf(
    token: str,
    request: Request,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> Response:
    row = await get_token_by_value(session, token)
    if not row:
        raise ApiError(
            "TOKEN_NOT_FOUND",
            "Чертёж не найден. Проверьте QR-код или обратитесь к инженеру.",
            status_code=404,
        )

    if token == "demo" or (not row.yandex_public_url and not row.yandex_public_path):
        log.info("PDF demo/static token=%s", token)
        return await _serve_demo_pdf(settings)

    public_url = (row.yandex_public_url or "").strip()
    public_path = (row.yandex_public_path or "").strip()
    log.info("PDF proxy token=%s path=%s", token, public_path)
    if not public_url or not public_path:
        raise ApiError(
            "PDF_UNAVAILABLE",
            "Чертёж временно недоступен. Сообщите в IT с указанием requestId.",
            status_code=503,
        )

    try:
        data, ctype = await download_public_file(public_url, public_path)
    except RuntimeError as e:
        raise ApiError(
            "PDF_UNAVAILABLE",
            "Не удалось загрузить чертёж с Диска. Попробуйте позже или обратитесь к инженеру.",
            status_code=502,
        ) from e

    if len(data) > MAX_PDF_BYTES:
        raise ApiError(
            "PDF_TOO_LARGE",
            "Чертёж слишком большой для телефона. Обратитесь к инженеру.",
            status_code=413,
        )

    if ctype and "pdf" not in ctype.lower() and not public_path.lower().endswith(".pdf"):
        raise ApiError(
            "PDF_INVALID",
            "Файл не является PDF. Обратитесь к инженеру.",
            status_code=415,
        )

    safe_name = "drawing.pdf"
    log.info("PDF served token=%s bytes=%s", token, len(data))
    return Response(
        content=data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{safe_name}"',
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
        },
    )
