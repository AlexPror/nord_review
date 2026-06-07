from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from nordreview_api.config import Settings, get_settings
from nordreview_api.db import get_session
from nordreview_api.errors import ApiError
from nordreview_api.logging_setup import get_logger
from nordreview_api.services.disk_scan import scan_project_pdfs
from nordreview_api.services.tokens import (
    import_project_from_disk,
    landing_url,
    list_tokens,
    qr_png_bytes,
    token_to_admin_dict,
)
from nordreview_api.services.qr_catalog_pdf import build_qr_catalog_pdf

router = APIRouter(prefix="/api/admin", tags=["admin"])
log = get_logger("admin")


class DiskImportBody(BaseModel):
    public_url: str = Field(..., min_length=8)
    project_path: str = Field(..., min_length=1)
    project_code: str = Field(..., min_length=1, max_length=64)
    project_name: str = Field(..., min_length=1, max_length=256)
    document_date: date | None = None
    replace_existing: bool = False


class DiskScanQuery(BaseModel):
    public_url: str
    project_path: str


@router.get("/tokens")
async def admin_list_tokens(
    request: Request,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> dict:
    rows = await list_tokens(session)
    return {
        "publicWebUrl": settings.public_web_url,
        "items": [token_to_admin_dict(r, settings.public_web_url) for r in rows],
        "total": len(rows),
    }


@router.post("/disk/scan")
async def admin_disk_scan(body: DiskImportBody) -> dict:
    try:
        pdfs = await scan_project_pdfs(body.public_url.strip(), body.project_path.strip())
    except RuntimeError as e:
        log.error("Disk scan failed: %s", e)
        raise ApiError("DISK_SCAN_FAILED", str(e)[:400], status_code=502) from e
    log.info("Disk scan path=%s pdfs=%s", body.project_path, len(pdfs))
    return {
        "total": len(pdfs),
        "modules": len({p.module_code for p in pdfs}),
        "items": [
            {
                "module": p.module_label,
                "profileSlot": p.profile_slot,
                "fileName": p.file_name,
                "publicPath": p.public_subpath,
                "sizeBytes": p.size,
            }
            for p in pdfs
        ],
    }


@router.post("/disk/import")
async def admin_disk_import(
    body: DiskImportBody,
    session: AsyncSession = Depends(get_session),
) -> dict:
    try:
        result = await import_project_from_disk(
            session,
            public_url=body.public_url.strip(),
            project_path=body.project_path.strip(),
            project_code=body.project_code.strip(),
            project_name=body.project_name.strip(),
            document_date=body.document_date,
            replace_existing=body.replace_existing,
        )
    except RuntimeError as e:
        log.error("Disk import failed: %s", e)
        raise ApiError("DISK_IMPORT_FAILED", str(e)[:400], status_code=502) from e
    log.info("Disk import result: %s", result)
    return result


@router.get("/qr/{token}.png")
async def admin_qr_png(
    token: str,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> Response:
    rows = await list_tokens(session)
    known = {r.token for r in rows}
    if token not in known:
        raise ApiError("TOKEN_NOT_FOUND", "Токен не найден", status_code=404)
    url = landing_url(settings.public_web_url, token)
    data = qr_png_bytes(url)
    return Response(
        content=data,
        media_type="image/png",
        headers={"Cache-Control": "private, max-age=3600"},
    )


@router.get("/qr/catalog.pdf")
async def admin_qr_catalog_pdf(
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
    include_demo: bool = False,
) -> Response:
    rows = await list_tokens(session)
    try:
        data = build_qr_catalog_pdf(
            public_web_url=settings.public_web_url,
            rows=rows,
            include_demo=include_demo,
        )
    except ValueError as e:
        raise ApiError("QR_CATALOG_EMPTY", str(e), status_code=404) from e
    except RuntimeError as e:
        log.error("QR catalog PDF failed: %s", e)
        raise ApiError("QR_CATALOG_FAILED", str(e)[:400], status_code=500) from e

    stamp = date.today().isoformat()
    filename = f"NordReview-QR-{stamp}.pdf"
    log.info("QR catalog PDF bytes=%s tokens=%s", len(data), len(rows))
    return Response(
        content=data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-store",
        },
    )
