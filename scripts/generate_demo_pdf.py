#!/usr/bin/env python3
"""Generate demo PDF for stage 1 (no external deps)."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "apps" / "api" / "static" / "demo" / "sample.pdf"


def build_minimal_pdf(title: str = "NordReview Demo") -> bytes:
    """Minimal valid PDF 1.4 with one page and title text."""
    content = f"BT /F1 24 Tf 72 700 Td ({title}) Tj ET"
    content_bytes = content.encode("latin-1", errors="replace")
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
        ),
        f"4 0 obj\n<< /Length {len(content_bytes)} >>\nstream\n".encode()
        + content_bytes
        + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    body = b"".join(objects)
    xref_offset = len(b"%PDF-1.4\n") + len(body) + len(b"\nxref\n0 6\n0000000000 65535 f \n")
    # Build with proper xref — simpler approach: fixed layout
    parts: list[bytes] = [b"%PDF-1.4\n"]
    offsets: list[int] = [0]
    for obj in objects:
        offsets.append(sum(len(p) for p in parts))
        parts.append(obj)
    xref_start = sum(len(p) for p in parts)
    xref = b"xref\n0 6\n"
    xref += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        xref += f"{off:010d} 00000 n \n".encode()
    trailer = (
        b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n"
        + str(xref_start).encode()
        + b"\n%%EOF\n"
    )
    return b"".join(parts) + xref + trailer


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(build_minimal_pdf("NordReview Demo - NordFox"))
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
