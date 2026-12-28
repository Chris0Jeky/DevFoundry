"""Behavior checks for the standalone demo. All requests stay inside the browser."""
import os
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


PAGE = Path(__file__).resolve().parents[1] / "web-demo.html"
BASE = "http://localhost:5000/api/tools/"
CARDS = [
    ("Format JSON", "json", "json.formatter", {"indentSize": "4"}, "Processing..."),
    ("Convert", "yaml", "json.yaml", {"mode": "json-to-yaml"}, "Processing..."),
    ("Encode", "base64", "encoding.base64", {"mode": "encode"}, "Processing..."),
    ("Decode", "base64", "encoding.base64", {"mode": "decode"}, "Processing..."),
    ("Generate UUIDs", "uuid", "generation.uuid", {"count": "3"}, "Generating..."),
    ("Calculate Hash", "hash", "crypto.hash", {"algorithm": "sha512"}, "Calculating..."),
]


class DemoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_PATH") or None
        )
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(service_workers="block")
        self.addCleanup(self.page.close)
        self.page.route("**/*", lambda route: route.abort())
        # No HTTP server, API processes, or external assets needed.
        self.page.evaluate("""() => {
            window.sent = [];
            window.fetch = (url, init) => {
                if (!init) return Promise.resolve({ok: true});
                sent.push([url, init.method, JSON.parse(init.body)]);
                return new Promise((resolve, reject) => {
                    window.answer = result => resolve({json: async () => result});
                    window.disconnect = () => reject(new Error("offline test"));
                });
            };
        }""")
        self.page.set_content(PAGE.read_text(encoding="utf-8"))

    def test_tool_cards(self):
        page = self.page
        for selector, value in [("json-indent", "4"), ("yaml-direction", "json-to-yaml"),
                                ("uuid-count", "3"), ("hash-algorithm", "sha512")]:
            page.locator(f"#{selector}").select_option(value)
        for label, card, tool, params, pending in CARDS:
            with self.subTest(card=label):
                text = "" if card == "uuid" else "Example: <label> & Ω"
                if text:
                    page.locator(f"#{card}-input").fill(text)
                button = page.get_by_role("button", name=label, exact=True)
                out = page.locator(f"#{card}-output")
                for ok in (True, False):
                    button.click()
                    expect(out).to_have_text(pending)
                    expect(out).to_have_class("output")
                    self.assertEqual(page.evaluate("sent.splice(0)"), [
                        [BASE + tool + "/run", "POST", {"text": text, "parameters": params}]
                    ])
                    result = {"success": ok, "outputText": "<em>OK</em>\nΩ", "errorMessage": "invalid"}
                    page.evaluate("reply => answer(reply)", result)
                    expect(out).to_have_class("output success" if ok else "output error")
                    self.assertEqual(out.text_content(), result["outputText"] if ok else "Error: invalid")
                    self.assertEqual(out.locator("*").count(), 0)

    def test_minify_and_offline_failure(self):
        page = self.page
        page.locator("#json-indent").select_option("0")
        page.get_by_role("button", name="Format JSON", exact=True).click()
        self.assertEqual(page.evaluate("sent[0][2]"), {"text": "", "parameters": {"minify": "true"}})
        page.evaluate("disconnect()")
        out = page.locator("#json-output")
        expect(out).to_have_class("output error")
        expect(out).to_have_text("Error: Network error: offline test. Make sure the API is running.")


if __name__ == "__main__":
    unittest.main()
