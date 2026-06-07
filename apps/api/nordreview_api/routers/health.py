from fastapi import APIRouter, Request

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("")
async def liveness() -> dict[str, str]:
    return {"status": "ok", "service": "nordreview-api"}


@router.get("/ready")
async def readiness(request: Request) -> dict[str, str | bool]:
    engine = request.app.state.db_engine
    db_ok = False
    if engine is not None:
        from nordreview_api.db import check_db

        db_ok = await check_db(engine)
    return {
        "status": "ok" if db_ok else "degraded",
        "service": "nordreview-api",
        "database": db_ok,
    }
