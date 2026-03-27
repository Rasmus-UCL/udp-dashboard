import asyncio
import json
import logging
import websockets
from device_store import DeviceStore
from config import WS_PORT

logger = logging.getLogger(__name__)

_clients: set = set()


async def _broadcast(queue: asyncio.Queue):
    while True:
        event = await queue.get()
        if not _clients:
            continue
        message = json.dumps(event)
        await asyncio.gather(
            *[client.send(message) for client in _clients],
            return_exceptions=True,
        )


async def _handler(websocket, store: DeviceStore):
    _clients.add(websocket)
    logger.info("Client connected: %s (total: %d)", websocket.remote_address, len(_clients))
    try:
        snapshot = json.dumps({"type": "snapshot", "devices": store.snapshot()})
        await websocket.send(snapshot)
        await websocket.wait_closed()
    finally:
        _clients.discard(websocket)
        logger.info("Client disconnected (total: %d)", len(_clients))


async def start(store: DeviceStore, queue: asyncio.Queue):
    asyncio.create_task(_broadcast(queue))
    async with websockets.serve(
        lambda ws: _handler(ws, store),
        "0.0.0.0",
        WS_PORT,
    ):
        logger.info("WebSocket server started on port %d", WS_PORT)
        await asyncio.Future()  # run forever
