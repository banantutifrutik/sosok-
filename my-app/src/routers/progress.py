import asyncio
import json

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

router = APIRouter(tags=["progress"])


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


async def _gen(request: Request):
    steps = [10, 25, 40, 55, 70, 85, 100]
    for v in steps:
        if await request.is_disconnected():
            return
        yield _sse("progress", {"value": v, "message": f"Обработка {v}%"})
        await asyncio.sleep(0.8)
    if not await request.is_disconnected():
        yield _sse("complete", {"value": 100, "message": "Готово"})


@router.get("/api/progress")
async def progress(request: Request):
    return StreamingResponse(
        _gen(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )