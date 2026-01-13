import asyncio
import json
from datetime import datetime
from fastapi import APIRouter, WebSocket

router = APIRouter()

@router.websocket("/ws/stream")
async def stream(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            payload = {
                "type": "heartbeat",
                "timestamp": datetime.utcnow().isoformat(),
            }
            await ws.send_text(json.dumps(payload))
            await asyncio.sleep(5)
    finally:
        await ws.close()
