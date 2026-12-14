import hmac
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request

from chiptabot.schemas import ScanRequest

router = APIRouter(prefix="/v1/gate", tags=["sandbox gate"])


@router.post("/scans")
async def scan(request: Request, payload: ScanRequest, staff_token: Annotated[str, Header()] = ""):
    service = request.app.state.service
    settings = service.settings
    if not settings.sandbox_enabled or settings.sandbox_staff_token is None or settings.sandbox_match_id is None:
        raise HTTPException(404, "Sandbox gate is not configured")
    if not hmac.compare_digest(staff_token.encode(), settings.sandbox_staff_token.get_secret_value().encode()):
        raise HTTPException(401, "Invalid staff authentication")
    result = await service.scan(settings.sandbox_match_id, settings.sandbox_gate, payload.scan_id, payload.qr_token)
    return {"result": result}
