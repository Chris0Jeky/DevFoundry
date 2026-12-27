from playwright.sync_api import expect

from browser_support import BrowserCase


class StartupTests(BrowserCase):
    def test_json_yaml_panel_switches_examples_in_production_build(self):
        self.page.goto(self.url + "/tool/json.yaml")
        expect(self.page.get_by_role("heading", name="JSON / YAML")).to_be_visible()
        example = self.page.locator("textarea").first
        expect(example).to_have_attribute("placeholder", '{"key": "value"}')
        self.page.get_by_role("combobox").select_option("yaml-to-json")
        expect(example).to_have_attribute("placeholder", "key: value")
