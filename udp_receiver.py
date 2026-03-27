import asyncio
import json
import logging
from config import UDP_PORT, DEVICE_ID_STRATEGY
from device_store import DeviceStore

logger = logging.getLogger(__name__)


class UDPProtocol(asyncio.DatagramProtocol):
    def __init__(self, store: DeviceStore, queue: asyncio.Queue):
        self._store = store
        self._queue = queue

    def datagram_received(self, data: bytes, addr: tuple):
        try:
            raw = data.decode("utf-8", errors="replace").strip()
        except Exception as e:
            logger.warning("Failed to decode datagram from %s: %s", addr, e)
            return

        if DEVICE_ID_STRATEGY == "payload" and ":" in raw:
            device_id, _, command = raw.partition(":")
            device_id = device_id.strip()
            command = command.strip()
        else:
            device_id = f"{addr[0]}:{addr[1]}"
            command = raw

        if not device_id or not command:
            logger.debug("Ignoring empty packet from %s", addr)
            return

        entry = self._store.append(device_id, command, addr)
        event = {"type": "event", "device_id": device_id, "entry": entry}

        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            logger.warning("Event queue full, dropping event from %s", addr)

    def error_received(self, exc: Exception):
        logger.error("UDP error: %s", exc)

    def connection_lost(self, exc: Exception | None):
        if exc:
            logger.error("UDP connection lost: %s", exc)


async def start(store: DeviceStore, queue: asyncio.Queue):
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(
        lambda: UDPProtocol(store, queue),
        local_addr=("0.0.0.0", UDP_PORT),
    )
    logger.info("UDP listener started on port %d", UDP_PORT)
    try:
        await asyncio.Future()  # run forever
    finally:
        transport.close()
