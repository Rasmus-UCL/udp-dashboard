import asyncio
import logging
import mimetypes
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from config import HTTP_PORT

logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"
TEMPLATES_DIR = Path(__file__).parent / "templates"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._serve_file(TEMPLATES_DIR / "index.html", "text/html")
        elif self.path.startswith("/static/"):
            filename = self.path[len("/static/"):]
            self._serve_file(STATIC_DIR / filename)
        else:
            self.send_error(404)

    def _serve_file(self, path: Path, content_type: str | None = None):
        if not path.exists():
            self.send_error(404)
            return
        data = path.read_bytes()
        if content_type is None:
            content_type, _ = mimetypes.guess_type(str(path))
            content_type = content_type or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        logger.debug("HTTP %s", fmt % args)


async def start():
    server = HTTPServer(("0.0.0.0", HTTP_PORT), Handler)
    logger.info("HTTP server started on port %d", HTTP_PORT)
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, server.serve_forever)
