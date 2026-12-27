from playwright.sync_api import expect

from browser_support import BrowserCase


class ValidationMessageTests(BrowserCase):
    def run_with(self, tool_id, value, button, status, body):
        self.page.route("**/api/tools/*/run", lambda route: route.fulfill(
            status=status, json=body, headers={"Access-Control-Allow-Origin": self.url}
        ))
        self.page.goto(self.url + "/tool/" + tool_id)
        self.page.locator("textarea").first.fill(value)
        self.page.get_by_role("button", name=button).click()
        return self.page.locator(".error-message")

    def test_json_validation_message_not_transport_status(self):
        field = self.run_with("json.formatter", "{example", "Format JSON", 400,
                              {"success": False, "errorMessage": "Expected a quoted key at position 1."})
        expect(field).to_have_text("Expected a quoted key at position 1.")
        self.assertIsNone(self.page.evaluate("localStorage.getItem('devfoundry-history')"))
        expect(self.page.locator(".tool-item.active")).to_be_visible()

    def test_base64_validation_message(self):
        self.page.route("**/api/tools/*/run", lambda route: route.fulfill(
            status=400, json={"success": False, "errorMessage": "Input is not valid Base64."},
            headers={"Access-Control-Allow-Origin": self.url}
        ))
        self.page.goto(self.url + "/tool/encoding.base64")
        self.page.get_by_role("combobox").select_option("decode")
        self.page.locator("textarea").first.fill("example!")
        self.page.get_by_role("button", name="Decode").click()
        expect(self.page.locator(".error-message")).to_have_text("Input is not valid Base64.")

    def test_unexpected_responses_remain_transport_errors(self):
        for status, body in [(400, {"message": "unexpected metadata"}),
                             (400, {"success": True, "errorMessage": "unexpected success"}),
                             (404, {"success": False, "errorMessage": "missing fixture"}),
                             (500, {"success": False, "errorMessage": "internal fixture"})]:
            with self.subTest(status=status, body=body):
                field = self.run_with("json.formatter", "{example", "Format JSON", status, body)
                expect(field).to_have_text(f"Request failed with status code {status}")
                self.page.unroute("**/api/tools/*/run")

    def test_successful_response_still_displays_result(self):
        self.run_with("json.formatter", "{}", "Format JSON", 200,
                      {"success": True, "outputText": "{}", "metadata": {}})
        expect(self.page.locator("textarea[readonly]")).to_have_value("{}")
        expect(self.page.locator(".error-message")).to_have_count(0)
