from playwright.sync_api import expect

from browser_support import BrowserCase


class ToolNavigationTests(BrowserCase):
    def assert_panel(self, path, name):
        expect(self.page).to_have_url(self.url + path)
        expect(self.page.get_by_role("heading", name=name, exact=True)).to_be_visible()
        active = self.page.locator(".tool-item.active .tool-name")
        if name == "Welcome to DevFoundry":
            expect(active).to_have_count(0)
        else:
            expect(active).to_have_text(name)

    def test_history_tracks_selection_in_both_directions(self):
        self.page.goto(self.url)
        self.page.get_by_text("JSON Formatter", exact=True).first.click()
        self.assert_panel("/tool/json.formatter", "JSON Formatter")
        self.page.get_by_text("Base64", exact=True).first.click()
        self.assert_panel("/tool/encoding.base64", "Base64")
        self.page.go_back()
        self.assert_panel("/tool/json.formatter", "JSON Formatter")
        self.page.go_back()
        self.assert_panel("/", "Welcome to DevFoundry")
        self.page.go_forward()
        self.assert_panel("/tool/json.formatter", "JSON Formatter")
        self.page.go_forward()
        self.assert_panel("/tool/encoding.base64", "Base64")

    def test_direct_link_and_unknown_tool(self):
        self.page.goto(self.url + "/tool/encoding.base64")
        self.assert_panel("/tool/encoding.base64", "Base64")
        self.page.goto(self.url + "/tool/not-in-catalog")
        self.assert_panel("/tool/not-in-catalog", "Welcome to DevFoundry")

    def test_sidebar_tool_can_be_opened_with_keyboard(self):
        self.page.goto(self.url)
        link = self.page.get_by_role("link").filter(has_text="Base64")
        expect(link).to_have_attribute("href", "/tool/encoding.base64")
        link.focus()
        self.page.keyboard.press("Enter")
        self.assert_panel("/tool/encoding.base64", "Base64")
