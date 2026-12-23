"""FastAPI v1 routes: Live SSE Events."""
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.events import broadcaster
from app.security import Actor, require_role

router = APIRouter(prefix="/events", tags=["Live Events"])


@router.get("")
async def api_stream_events(_actor: Actor = Depends(require_role("viewer"))):
    return StreamingResponse(broadcaster.subscribe(), media_type="text/event-stream")
