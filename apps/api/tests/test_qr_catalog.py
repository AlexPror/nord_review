from __future__ import annotations

from datetime import date

import pytest

from nordreview_api.models import NavToken
from nordreview_api.services.qr_catalog_pdf import build_qr_catalog_pdf


def _token(
    *,
    token: str,
    module_label: str,
    profile_slot: str,
    label: str,
    public_path: str,
    project_name: str = "МОКАП - 04.06.26",
) -> NavToken:
    return NavToken(
        token=token,
        project_code="MOKAP",
        project_name=project_name,
        module_code=module_label.replace(" ", "-"),
        module_label=module_label,
        profile_slot=profile_slot,
        label=label,
        yandex_public_path=public_path,
        document_date=date(2026, 6, 4),
        is_active=True,
    )


def test_build_qr_catalog_pdf_returns_pdf_bytes() -> None:
    rows = [
        _token(
            token="aaa111",
            module_label="Модуль 1",
            profile_slot="P1",
            label="Каркас левый",
            public_path="/МОКАП - 04.06.26/Модуль 1/01-karkas.pdf",
        ),
        _token(
            token="bbb222",
            module_label="Модуль 1",
            profile_slot="P2",
            label="Каркас правый",
            public_path="/МОКАП - 04.06.26/Модуль 1/02-karkas.pdf",
        ),
    ]
    data = build_qr_catalog_pdf(
        public_web_url="https://nr.example.test",
        rows=rows,
        generated_on=date(2026, 6, 6),
    )
    assert data.startswith(b"%PDF")
    assert len(data) > 5000


def test_build_qr_catalog_pdf_empty_raises() -> None:
    with pytest.raises(ValueError, match="Нет QR"):
        build_qr_catalog_pdf(public_web_url="https://nr.example.test", rows=[])
