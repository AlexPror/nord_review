from __future__ import annotations

import io
import secrets
from datetime import date

import qrcode
from qrcode.constants import ERROR_CORRECT_M
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from nordreview_api.models import NavToken
from nordreview_api.services.disk_scan import ScannedPdf, scan_project_pdfs


def generate_token() -> str:
    return secrets.token_urlsafe(16).replace("-", "x").replace("_", "y")[:22]


def landing_url(public_web_url: str, token: str) -> str:
    base = public_web_url.rstrip("/")
    return f"{base}/p/{token}"


def qr_png_bytes(url: str) -> bytes:
    qr = qrcode.QRCode(version=None, error_correction=ERROR_CORRECT_M, box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


async def count_active_tokens(session: AsyncSession) -> int:
    r = await session.execute(select(NavToken).where(NavToken.is_active.is_(True)))
    return len(r.scalars().all())


async def list_tokens(session: AsyncSession) -> list[NavToken]:
    r = await session.execute(
        select(NavToken).where(NavToken.is_active.is_(True)).order_by(
            NavToken.project_code, NavToken.module_code, NavToken.profile_slot
        )
    )
    return list(r.scalars().all())


async def get_token_by_value(session: AsyncSession, token: str) -> NavToken | None:
    r = await session.execute(
        select(NavToken).where(NavToken.token == token, NavToken.is_active.is_(True))
    )
    return r.scalar_one_or_none()


async def ensure_demo_token(session: AsyncSession, settings) -> None:
    existing = await get_token_by_value(session, "demo")
    if existing:
        return
    pdf_path = settings.demo_pdf_file
    size = pdf_path.stat().st_size if pdf_path.is_file() else None
    session.add(
        NavToken(
            token="demo",
            project_code="DEMO",
            project_name="Объект NordFox (демо)",
            module_code="M-001",
            module_label="M-001",
            profile_slot="P1",
            label="Каркас левый — демо",
            document_version=1,
            document_date=date(2026, 6, 1),
            pdf_size_bytes=size,
            yandex_public_url=None,
            yandex_public_path=None,
            yandex_pdf_path=None,
        )
    )
    await session.commit()


async def import_project_from_disk(
    session: AsyncSession,
    *,
    public_url: str,
    project_path: str,
    project_code: str,
    project_name: str,
    document_date: date | None = None,
    replace_existing: bool = False,
) -> dict:
    scanned = await scan_project_pdfs(public_url, project_path)
    if not scanned:
        return {"created": 0, "skipped": 0, "total_pdfs": 0, "message": "PDF не найдены"}

    if replace_existing:
        r = await session.execute(
            select(NavToken).where(
                NavToken.project_code == project_code,
                NavToken.token != "demo",
            )
        )
        for row in r.scalars().all():
            await session.delete(row)
        await session.flush()

    created = 0
    skipped = 0
    for pdf in scanned:
        r = await session.execute(
            select(NavToken).where(NavToken.yandex_public_path == pdf.public_subpath)
        )
        existing = r.scalar_one_or_none()
        if existing:
            existing.project_code = project_code
            existing.project_name = project_name
            existing.module_code = pdf.module_code
            existing.module_label = pdf.module_label
            existing.profile_slot = pdf.profile_slot
            existing.label = pdf.file_name.rsplit(".", 1)[0]
            existing.yandex_public_url = public_url
            existing.pdf_size_bytes = pdf.size
            existing.document_date = document_date
            skipped += 1
            continue

        session.add(
            NavToken(
                token=generate_token(),
                project_code=project_code,
                project_name=project_name,
                module_code=pdf.module_code,
                module_label=pdf.module_label,
                profile_slot=pdf.profile_slot,
                label=pdf.file_name.rsplit(".", 1)[0],
                yandex_public_url=public_url,
                yandex_public_path=pdf.public_subpath,
                document_version=1,
                document_date=document_date,
                pdf_size_bytes=pdf.size,
            )
        )
        created += 1

    await session.commit()
    return {
        "created": created,
        "skipped": skipped,
        "total_pdfs": len(scanned),
        "modules": len({p.module_code for p in scanned}),
    }


def nav_meta_from_token(row: NavToken) -> dict:
    size_mb = None
    if row.pdf_size_bytes:
        size_mb = round(row.pdf_size_bytes / (1024 * 1024), 2)
    return {
        "label": row.label,
        "project": row.project_name,
        "module": row.module_label or row.module_code,
        "profileSlot": row.profile_slot,
        "documentVersion": row.document_version,
        "documentDate": row.document_date.isoformat() if row.document_date else None,
        "pdfSizeMb": size_mb,
        "openUrl": f"/doc/{row.token}",
        "supportPhone": "+7 (495) 000-00-00",
    }


def token_to_admin_dict(row: NavToken, public_web_url: str) -> dict:
    meta = nav_meta_from_token(row)
    return {
        "token": row.token,
        "projectCode": row.project_code,
        "projectName": row.project_name,
        "moduleCode": row.module_code,
        "moduleLabel": row.module_label,
        "profileSlot": row.profile_slot,
        "label": row.label,
        "yandexPublicPath": row.yandex_public_path,
        "pdfSizeBytes": row.pdf_size_bytes,
        "landingUrl": landing_url(public_web_url, row.token),
        "qrImageUrl": f"/api/admin/qr/{row.token}.png",
        **meta,
    }
