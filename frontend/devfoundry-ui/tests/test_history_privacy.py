import json

from playwright.sync_api import expect

from browser_support import BrowserCase


HISTORY_KEY = "devfoundry-history"
FAVORITES_KEY = "devfoundry-favorites"
EXAMPLE_INPUT = "synthetic-example-input"
EXAMPLE_OUTPUT = "synthetic-example-output"


class HistoryPrivacyTests(BrowserCase):
    def seed_storage(self, entries):
        self.page.goto(self.url)
        self.page.evaluate(
            "(entries) => {for (const [key, value] of Object.entries(entries)) localStorage.setItem(key, value)}",
            entries,
        )
        self.page.reload()

    def saved_history(self):
        value = self.page.evaluate("(key) => localStorage.getItem(key)", HISTORY_KEY)
        return json.loads(value) if value is not None else None

    def test_legacy_records_keep_only_valid_metadata_and_latest_fifty(self):
        fixture = [
            {
                "toolId": "encoding.base64" if i % 2 else "json.formatter",
                "timestamp": 1000 + i,
                "input": EXAMPLE_INPUT,
                "output": EXAMPLE_OUTPUT,
                "other": {"sample": "synthetic-unused"},
            }
            for i in range(55)
        ]
        valid = [{"toolId": row["toolId"], "timestamp": row["timestamp"]} for row in fixture[-50:]]
        fixture.extend([None, {}, {"toolId": 12, "timestamp": 2000},
                        {"toolId": "json.formatter", "timestamp": "invalid"}])
        self.seed_storage({HISTORY_KEY: json.dumps(fixture)})
        expect(self.page.get_by_role("heading", name="Welcome to DevFoundry")).to_be_visible()
        self.assertEqual(self.saved_history(), valid)
        self.page.reload()
        self.assertEqual(self.saved_history(), valid)

    def test_success_adds_only_metadata_and_clear_removes_history(self):
        self.page.route("**/api/tools/*/run", lambda route: route.fulfill(
            status=200, json={"success": True, "outputText": EXAMPLE_OUTPUT, "metadata": {}},
            headers={"Access-Control-Allow-Origin": self.url},
        ))
        self.page.goto(self.url + "/tool/json.formatter")
        self.page.locator("textarea").first.fill(EXAMPLE_INPUT)
        self.page.get_by_role("button", name="Format JSON").click()
        expect(self.page.locator("textarea[readonly]")).to_have_value(EXAMPLE_OUTPUT)
        rows = self.saved_history()
        self.assertEqual(len(rows), 1)
        self.assertEqual(set(rows[0]), {"toolId", "timestamp"})
        self.assertEqual(rows[0]["toolId"], "json.formatter")
        self.assertIsInstance(rows[0]["timestamp"], int)
        self.page.reload()
        self.assertEqual(self.saved_history(), rows)
        self.page.get_by_role("button", name="Clear history").click()
        self.assertIsNone(self.saved_history())
        expect(self.page.get_by_text("No recent tool activity.")).to_be_visible()

    def test_malformed_snapshots_do_not_break_navigation(self):
        for payload in ("{", "{}", "null", "17"):
            with self.subTest(payload=payload):
                self.seed_storage({HISTORY_KEY: payload, FAVORITES_KEY: payload})
                expect(self.page.get_by_role("link").filter(has_text="Base64")).to_be_visible()
                self.assertIsNone(self.saved_history())

    def test_failed_legacy_overwrite_falls_back_to_removing_history(self):
        # A synthetic write-denial fixture only; never reads real browser state.
        self.page.add_init_script(f"""
        const set = Storage.prototype.setItem;
        set.call(localStorage, {json.dumps(HISTORY_KEY)}, JSON.stringify([
            {{toolId: 'json.formatter', timestamp: 100, input: {json.dumps(EXAMPLE_INPUT)}}}
        ]));
        Storage.prototype.setItem = function(key, value) {{
            if (key === {json.dumps(HISTORY_KEY)}) throw new Error('fixture write denied');
            return set.call(this, key, value);
        }};
        """)
        self.page.goto(self.url)
        expect(self.page.get_by_role("link").filter(has_text="Base64")).to_be_visible()
        self.assertIsNone(self.saved_history())
        expect(self.page.get_by_text("Recent activity is kept for this session only.")).to_be_visible()

    def test_blocked_history_storage_reports_uncleared_legacy_without_breaking_tools(self):
        self.page.add_init_script(f"""
        const set = Storage.prototype.setItem;
        const remove = Storage.prototype.removeItem;
        set.call(localStorage, {json.dumps(HISTORY_KEY)}, JSON.stringify([
            {{toolId: 'json.formatter', timestamp: 100, input: {json.dumps(EXAMPLE_INPUT)}}}
        ]));
        Storage.prototype.setItem = function(key, value) {{
            if (key === {json.dumps(HISTORY_KEY)}) throw new Error('fixture write denied');
            return set.call(this, key, value);
        }};
        Storage.prototype.removeItem = function(key) {{
            if (key === {json.dumps(HISTORY_KEY)}) throw new Error('fixture removal denied');
            return remove.call(this, key);
        }};
        """)
        self.page.route("**/api/tools/*/run", lambda route: route.fulfill(
            status=200, json={"success": True, "outputText": EXAMPLE_OUTPUT, "metadata": {}},
            headers={"Access-Control-Allow-Origin": self.url},
        ))
        self.page.goto(self.url + "/tool/json.formatter")
        expect(self.page.get_by_role("status")).to_contain_text("Clear this site's browser data")
        self.page.locator("textarea").first.fill(EXAMPLE_INPUT)
        self.page.get_by_role("button", name="Format JSON").click()
        expect(self.page.locator("textarea[readonly]")).to_have_value(EXAMPLE_OUTPUT)
        expect(self.page.get_by_text("2 recent runs")).to_be_visible()
        self.page.get_by_role("button", name="Clear history").click()
        expect(self.page.get_by_text("No recent tool activity.")).to_be_visible()
        expect(self.page.get_by_role("status")).to_contain_text("Clear this site's browser data")

    def test_storage_access_denied_does_not_prevent_app_mounting(self):
        self.page.add_init_script("""
        for (const method of ['getItem', 'setItem', 'removeItem']) {
            const original = Storage.prototype[method];
            Storage.prototype[method] = function(key, ...args) {
                if (key.startsWith('devfoundry-')) throw new Error('fixture storage denied');
                return original.call(this, key, ...args);
            };
        }
        """)
        self.page.goto(self.url)
        expect(self.page.get_by_role("link").filter(has_text="Base64")).to_be_visible()
        expect(self.page.get_by_role("status")).to_contain_text("Clear this site's browser data")
        favorite = self.page.locator(".tool-item").filter(has_text="Base64").get_by_role("button")
        favorite.click()
        expect(favorite).to_have_attribute("title", "Remove from favorites")
