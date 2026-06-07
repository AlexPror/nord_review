"""Import MOKAP PDFs from Yandex Disk public folder into nav_tokens."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# apps/api on path when run from repo root
API_ROOT = Path(__file__).resolve().parent.parent / "apps" / "api"
sys.path.insert(0, str(API_ROOT))

from dotenv import load_dotenv

load_dotenv(API_ROOT.parent.parent / ".env", encoding="utf-8")
load_dotenv(API_ROOT / ".env", encoding="utf-8")

from nordreview_api.config import get_settings
from nordreview_api.db import create_engine, create_session_factory, init_db
from nordreview_api.services.tokens import ensure_demo_token, import_project_from_disk, list_tokens


async def main() -> None:
    settings = get_settings()
    (API_ROOT / "data").mkdir(parents=True, exist_ok=True)
    engine = create_engine(settings)
    await init_db(engine)
    factory = create_session_factory(engine)
    async with factory() as session:
        await ensure_demo_token(session, settings)
        result = await import_project_from_disk(
            session,
            public_url=settings.yandex_disk_public_url.strip(),
            project_path=settings.yandex_disk_project_path.strip(),
            project_code=settings.yandex_disk_project_code.strip(),
            project_name=settings.yandex_disk_project_name.strip(),
            replace_existing="--replace" in sys.argv,
        )
        rows = await list_tokens(session)
    await engine.dispose()
    print("Import result:", result)
    print("Active tokens:", len(rows))
    for row in rows:
        if row.token == "demo":
            continue
        print(f"  {row.module_label} {row.profile_slot}: /p/{row.token}")


if __name__ == "__main__":
    asyncio.run(main())
