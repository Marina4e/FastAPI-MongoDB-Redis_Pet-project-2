"""
Browser smoke-check for the FastAPI dashboard.

Run it after Docker Compose is up:
    python tests/browser_dashboard_check.py
"""

from __future__ import annotations

import json
import time

from playwright.sync_api import expect, sync_playwright


DASHBOARD_URL = "http://127.0.0.1:8000/dashboard"


def wait_for_image_task_success(page, timeout_seconds: int = 30) -> dict:
    deadline = time.time() + timeout_seconds

    while time.time() < deadline:
        page.get_by_role("button", name="Check Status").click()
        result_text = page.locator("#imageResult").inner_text()
        result = json.loads(result_text)

        if result.get("state") == "SUCCESS":
            return result

        time.sleep(1)

    raise AssertionError("Image task did not finish with SUCCESS in time.")


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page(viewport={"width": 1365, "height": 900})

        page.goto(DASHBOARD_URL)

        expect(page.get_by_role("heading", name="FastAPI Project Dashboard")).to_be_visible()
        expect(page.get_by_role("button", name="Create To-Do")).to_be_visible()
        expect(page.get_by_role("button", name="Send To RabbitMQ")).to_be_visible()
        expect(page.get_by_role("button", name="Send Small Image")).to_be_visible()
        expect(page.get_by_role("button", name="Send Large Image")).to_be_visible()

        page.locator("#todoTitle").fill("Playwright dashboard check")
        page.locator("#todoDescription").fill("Created by browser automation")
        page.get_by_role("button", name="Create To-Do").click()
        expect(page.locator("#todoList")).to_contain_text("Playwright dashboard check")

        page.locator("#rabbitTask").fill("Playwright RabbitMQ check")
        page.get_by_role("button", name="Send To RabbitMQ").click()
        expect(page.locator("#rabbitResult")).to_contain_text("Task sent")

        page.locator("#sampleImageSelect").select_option(label="small_landscape.jpg (16 KB)")
        page.get_by_role("button", name="Use For Small").click()
        page.get_by_role("button", name="Send Small Image").click()
        small_result = wait_for_image_task_success(page)
        assert small_result["result"]["type"] == "small"
        expect(page.locator("#processedImagePreview")).to_be_visible()

        page.locator("#sampleImageSelect").select_option(label="large_banner.jpg (129 KB)")
        page.get_by_role("button", name="Use For Large").click()
        page.locator("#largeWatermarkText").fill("Playwright MiBrend 2026")
        page.get_by_role("button", name="Send Large Image").click()
        large_result = wait_for_image_task_success(page)
        assert large_result["result"]["type"] == "large"
        assert large_result["result"]["watermark"] == "Playwright MiBrend 2026"
        expect(page.locator("#processedImagePreview")).to_be_visible()

        page.screenshot(path="media/processed/playwright_dashboard_check.png", full_page=True)
        browser.close()

        print("Dashboard browser check passed.")
        print("Screenshot: media/processed/playwright_dashboard_check.png")


if __name__ == "__main__":
    main()
