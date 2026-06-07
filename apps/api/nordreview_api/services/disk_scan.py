from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

DISK_API = "https://cloud-api.yandex.net/v1/disk"


def normalize_embedded_item(raw: dict[str, Any]) -> dict[str, Any]:
    t = str(raw.get("type") or "")
    file_link = raw.get("file")
    if isinstance(file_link, str):
        href = file_link
    elif isinstance(file_link, dict):
        href = str(file_link.get("href") or "")
    else:
        href = ""
    return {
        "type": "dir" if t == "dir" else "file",
        "name": str(raw.get("name") or ""),
        "path": str(raw.get("path") or ""),
        "mime_type": raw.get("mime_type"),
        "size": raw.get("size"),
        "href": href or None,
    }


def _normalize_public_path(path: str) -> str:
    p = path.strip()
    if not p:
        return ""
    if not p.startswith("/"):
        p = f"/{p}"
    return p


def _join_public_path(*parts: str) -> str:
    cleaned = [p.strip().strip("/") for p in parts if p and p.strip()]
    if not cleaned:
        return ""
    return "/" + "/".join(cleaned)


async def list_public_resources(
    public_url: str,
    path: str = "",
    *,
    limit: int = 200,
    offset: int = 0,
) -> dict[str, Any]:
    params: dict[str, Any] = {
        "public_key": public_url.strip(),
        "limit": limit,
        "offset": offset,
    }
    sub_path = _normalize_public_path(path)
    if sub_path:
        params["path"] = sub_path
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(f"{DISK_API}/public/resources", params=params)
    if r.status_code >= 400:
        raise RuntimeError(f"yandex_disk list: {r.status_code} {r.text[:400]}")
    return r.json()


async def list_public_folder(
    public_url: str,
    path: str = "",
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    offset = 0
    limit = 200
    while True:
        data = await list_public_resources(public_url, path, limit=limit, offset=offset)
        if isinstance(data, dict) and data.get("type") == "file" and not (data.get("_embedded") or {}).get(
            "items"
        ):
            return [normalize_embedded_item(data)]
        emb = data.get("_embedded") or {}
        batch = [
            normalize_embedded_item(x)
            for x in (emb.get("items") or [])
            if isinstance(x, dict)
        ]
        items.extend(batch)
        total = emb.get("total")
        offset += len(batch)
        if not batch or (isinstance(total, int) and offset >= total):
            break
    return items


async def download_public_file(public_url: str, path: str) -> tuple[bytes, str | None]:
    params: dict[str, Any] = {"public_key": public_url.strip()}
    sub_path = _normalize_public_path(path)
    if sub_path:
        params["path"] = sub_path
    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        r = await client.get(f"{DISK_API}/public/resources/download", params=params)
    if r.status_code >= 400:
        raise RuntimeError(f"yandex_disk download href: {r.status_code} {r.text[:400]}")
    href = str((r.json() or {}).get("href") or "")
    if not href:
        raise RuntimeError("yandex_disk download: empty href")
    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        r2 = await client.get(href)
    if r2.status_code >= 400:
        raise RuntimeError(f"yandex_disk fetch: {r2.status_code}")
    ctype = r2.headers.get("content-type")
    return r2.content, ctype


@dataclass
class ScannedPdf:
    module_code: str
    module_label: str
    profile_slot: str
    file_name: str
    public_subpath: str
    size: int | None
    mime_type: str | None


def _profile_slot(index: int) -> str:
    return f"P{index + 1}"


async def scan_project_pdfs(public_url: str, project_path: str) -> list[ScannedPdf]:
    """Scan project folder: each subfolder = module, each PDF = profile slot P1..Pn."""
    project_items = await list_public_folder(public_url, project_path)
    modules = [x for x in project_items if x.get("type") == "dir"]
    modules.sort(key=lambda x: str(x.get("name") or ""))

    result: list[ScannedPdf] = []
    for mod in modules:
        mod_name = str(mod.get("name") or "")
        mod_code = mod_name.replace(" ", "-")[:64] or "module"
        mod_path = _join_public_path(project_path, mod_name)
        files = await list_public_folder(public_url, mod_path)
        pdfs = [
            f
            for f in files
            if f.get("type") == "file"
            and (
                str(f.get("mime_type") or "").endswith("pdf")
                or str(f.get("name") or "").lower().endswith(".pdf")
            )
        ]
        pdfs.sort(key=lambda x: str(x.get("name") or ""))
        for idx, pdf in enumerate(pdfs):
            file_name = str(pdf.get("name") or "")
            result.append(
                ScannedPdf(
                    module_code=mod_code,
                    module_label=mod_name,
                    profile_slot=_profile_slot(idx),
                    file_name=file_name,
                    public_subpath=_join_public_path(mod_path, file_name),
                    size=int(pdf["size"]) if pdf.get("size") is not None else None,
                    mime_type=str(pdf.get("mime_type") or "") or None,
                )
            )
    return result
