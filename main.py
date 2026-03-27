import asyncio
import logging
import sys
from device_store import DeviceStore
import udp_receiver
import ws_server
import http_server
from config import UDP_PORT, WS_PORT, HTTP_PORT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def main():
    store = DeviceStore()
    queue: asyncio.Queue = asyncio.Queue(maxsize=1000)

    logger.info("Starting UDP Dashboard")
    logger.info("  UDP listener  : 0.0.0.0:%d", UDP_PORT)
    logger.info("  WebSocket     : ws://localhost:%d", WS_PORT)
    logger.info("  Dashboard     : http://localhost:%d", HTTP_PORT)

    await asyncio.gather(
        udp_receiver.start(store, queue),
        ws_server.start(store, queue),
        http_server.start(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutting down.")
