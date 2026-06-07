from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from nordreview_api.db import get_session
from nordreview_api.errors import ApiError, request_id_from
from nordreview_api.logging_setup import get_logger
from nordreview_api.services.tokens import get_token_by_value, nav_meta_from_token

router = APIRouter(prefix="/api/nav", tags=["nav"])
log = get_logger("nav")


@router.get("/{token}")
async def get_nav(
    token: str,
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> dict:
    row = await get_token_by_value(session, token)
    if not row:
        log.warning("Token not found: %s", token)
        raise ApiError(
            "TOKEN_NOT_FOUND",
            "Ссылка недействительна или срок её действия истёк. Обратитесь к инженеру.",
            status_code=404,
        )
    request_id_from(request)
    log.info("Nav meta token=%s label=%s module=%s", token, row.label, row.module_code)
    return nav_meta_from_token(row)
