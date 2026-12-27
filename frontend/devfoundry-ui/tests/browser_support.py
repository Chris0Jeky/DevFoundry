"""Browser checks run only against the locally built UI and a synthetic tool catalog."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
import unittest
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


DIST = Path(__file__).resolve().parents[1] / "dist"
CATALOG = [
    {"id": tool_id, "displayName": name, "description": name, "category": "Examples",
     "tags": [], "parameters": []}
    for tool_id, name in [("json.yaml", "JSON / YAML"), ("json.formatter", "JSON Formatter"),
                          ("encoding.base64", "Base64")]
]


class StaticApp(SimpleHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path.startswith("/tool/"):
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, *args):
        pass


class BrowserCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (DIST / "index.html").is_file():
            raise RuntimeError("Build the frontend with npm run build before running these checks.")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(StaticApp, directory=DIST))
        cls.addClassCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.url = f"http://127.0.0.1:{server.server_port}"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        context = self.browser.new_context(service_workers="block")
        self.addCleanup(context.close)
        self.page = context.new_page()
        self.page.set_default_timeout(3000)
        context.route("**/*", self.handle_request)

    def handle_request(self, route):
        url = urlsplit(route.request.url)
        if url.path == "/api/tools" and route.request.method == "GET":
            return route.fulfill(json=CATALOG, headers={"Access-Control-Allow-Origin": self.url})
        if route.request.url.startswith(self.url + "/") and not url.path.startswith("/api/"):
            return route.continue_()
        return route.abort()
