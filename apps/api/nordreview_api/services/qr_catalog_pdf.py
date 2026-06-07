from __future__ import annotations

import io
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

from fpdf import FPDF

from nordreview_api.models import NavToken
from nordreview_api.services.tokens import landing_url, qr_png_bytes

MARGIN_MM = 12.0
PAGE_H_MM = 297.0
PAGE_W_MM = 210.0
COLS = 4
QR_MM = 36.0
ROW_H_MM = 54.0
MODULE_GAP_MM = 8.0

_FONT_CANDIDATES = (
    Path(__file__).resolve().parent.parent / "assets" / "fonts" / "DejaVuSans.ttf",
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
)


def _resolve_font_path() -> Path:
    for path in _FONT_CANDIDATES:
        if path.is_file():
            return path
    raise RuntimeError(
        "Не найден TTF-шрифт с кириллицей. Положите DejaVuSans.ttf в "
        "nordreview_api/assets/fonts/ или установите системный Arial/DejaVu."
    )


def _folder_path(public_path: str | None) -> str:
    if not public_path:
        return "—"
    cleaned = public_path.strip().strip("/")
    if "/" not in cleaned:
        return cleaned
    return cleaned.rsplit("/", 1)[0]


def _file_name(public_path: str | None) -> str:
    if not public_path:
        return ""
    return public_path.rstrip("/").split("/")[-1]


def _profile_sort_key(slot: str | None) -> tuple[int, str]:
    if not slot:
        return (999, "")
    m = re.match(r"^P(\d+)$", slot.strip(), re.I)
    if m:
        return (int(m.group(1)), slot)
    return (500, slot)


def _catalog_rows(rows: list[NavToken], *, include_demo: bool) -> list[NavToken]:
    out = [r for r in rows if r.is_active and (include_demo or r.token != "demo")]
    out.sort(key=lambda r: (r.project_code, r.module_label, _profile_sort_key(r.profile_slot)))
    return out


def _group_by_module(rows: list[NavToken]) -> list[tuple[str, list[NavToken]]]:
    buckets: dict[str, list[NavToken]] = defaultdict(list)
    order: list[str] = []
    for row in rows:
        key = row.module_label or row.module_code or "—"
        if key not in buckets:
            order.append(key)
        buckets[key].append(row)
    grouped: list[tuple[str, list[NavToken]]] = []
    for key in order:
        items = sorted(buckets[key], key=lambda r: _profile_sort_key(r.profile_slot))
        grouped.append((key, items))
    return grouped


class _CatalogPdf(FPDF):
    def __init__(self, font_path: Path) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.add_font("NR", "", str(font_path))
        self.set_auto_page_break(auto=False)


def build_qr_catalog_pdf(
    *,
    public_web_url: str,
    rows: list[NavToken],
    include_demo: bool = False,
    generated_on: date | None = None,
) -> bytes:
    catalog = _catalog_rows(rows, include_demo=include_demo)
    if not catalog:
        raise ValueError("Нет QR для экспорта")

    font_path = _resolve_font_path()
    pdf = _CatalogPdf(font_path)
    pdf.add_page()

    col_w = (PAGE_W_MM - 2 * MARGIN_MM) / COLS
    projects = sorted({r.project_name for r in catalog if r.project_name})
    project_title = projects[0] if len(projects) == 1 else " · ".join(projects[:3])
    stamp = (generated_on or date.today()).isoformat()

    pdf.set_font("NR", size=16)
    pdf.set_x(MARGIN_MM)
    pdf.cell(0, 9, "NordReview · QR-каталог", ln=True)
    pdf.set_font("NR", size=11)
    pdf.cell(0, 6, project_title, ln=True)
    pdf.set_font("NR", size=9)
    pdf.set_text_color(70, 80, 95)
    pdf.cell(0, 5, f"Дата: {stamp}  ·  Сканируйте QR камерой телефона", ln=True)
    pdf.cell(0, 5, f"Сервис: {public_web_url.rstrip('/')}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    y = pdf.get_y()

    def ensure_space(need_mm: float) -> None:
        nonlocal y
        if y + need_mm > PAGE_H_MM - MARGIN_MM:
            pdf.add_page()
            y = MARGIN_MM
            pdf.set_y(y)

    for module_label, items in _group_by_module(catalog):
        sample = items[0]
        folder = _folder_path(sample.yandex_public_path)
        header_h = 14.0
        rows_count = (len(items) + COLS - 1) // COLS
        block_h = header_h + rows_count * ROW_H_MM + MODULE_GAP_MM
        ensure_space(block_h)

        pdf.set_fill_color(232, 237, 245)
        pdf.set_font("NR", size=11)
        pdf.set_xy(MARGIN_MM, y)
        pdf.cell(PAGE_W_MM - 2 * MARGIN_MM, 7, f"Модуль: {module_label}", fill=True, ln=True)
        pdf.set_font("NR", size=8)
        pdf.set_text_color(60, 70, 85)
        pdf.set_x(MARGIN_MM)
        pdf.cell(0, 5, f"Папка на Диске: {folder}", ln=True)
        pdf.set_text_color(0, 0, 0)
        y = pdf.get_y() + 2

        for row_start in range(0, len(items), COLS):
            row_items = items[row_start : row_start + COLS]
            ensure_space(ROW_H_MM)
            y_row = y

            for col, token_row in enumerate(row_items):
                x = MARGIN_MM + col * col_w
                url = landing_url(public_web_url, token_row.token)
                qr = qr_png_bytes(url)
                qr_x = x + (col_w - QR_MM) / 2
                pdf.image(io.BytesIO(qr), x=qr_x, y=y_row, w=QR_MM, h=QR_MM)

                text_y = y_row + QR_MM + 1.5
                slot = token_row.profile_slot or "—"
                pdf.set_font("NR", size=10)
                pdf.set_xy(x, text_y)
                pdf.cell(col_w, 4, slot, align="C")

                pdf.set_font("NR", size=7)
                pdf.set_xy(x, text_y + 4)
                label = (token_row.label or "—").strip()
                pdf.multi_cell(col_w, 3.2, label[:80], align="C")

                file_line = _file_name(token_row.yandex_public_path)
                if file_line:
                    pdf.set_xy(x, pdf.get_y())
                    pdf.set_font("NR", size=6)
                    pdf.set_text_color(90, 100, 115)
                    pdf.multi_cell(col_w, 2.8, file_line[:72], align="C")
                    pdf.set_text_color(0, 0, 0)

            y = y_row + ROW_H_MM

        y += MODULE_GAP_MM
        pdf.set_y(y)

    pdf.set_font("NR", size=7)
    pdf.set_text_color(110, 120, 135)
    pdf.set_xy(MARGIN_MM, PAGE_H_MM - 10)
    pdf.cell(0, 4, "NordFox · NordReview · QR не меняются при обновлении PDF на Диске")

    out = pdf.output()
    return bytes(out)
