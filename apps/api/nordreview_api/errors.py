import uuid
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse


class ApiError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def request_id_from(request: Request) -> str:
    existing = getattr(request.state, "request_id", None)
    if existing:
        return existing
    rid = f"req_{uuid.uuid4().hex[:12]}"
    request.state.request_id = rid
    return rid


def error_response(request: Request, code: str, message: str, status_code: int) -> JSONResponse:
    rid = request_id_from(request)
    body: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "requestId": rid,
        }
    }
    return JSONResponse(status_code=status_code, content=body, headers={"X-Request-Id": rid})


async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return error_response(request, exc.code, exc.message, exc.status_code)
