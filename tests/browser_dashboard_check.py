"""
Браузерна smoke-перевірка панелі керування FastAPI.

Запускайте після старту Docker Compose:
    python tests/browser_dashboard_check.py
"""

from __future__ import annotations

import re
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


DASHBOARD_URL = "http://127.0.0.1:8000/dashboard"
UPLOAD_FIXTURE = (
    Path(__file__).resolve().parents[1] / "media" / "samples" / "small_square.jpg"
)


def get_sample_option_value(page, file_name: str) -> str:
    options = page.locator("#sampleImageSelect option")
    option_count = options.count()

    for index in range(option_count):
        option = options.nth(index)
        if file_name in option.text_content():
            return option.get_attribute("value")

    raise AssertionError(f"Не знайдено тестове зображення з назвою {file_name}.")


def wait_for_task_id(page, previous_task_id: str = "", timeout_seconds: int = 15) -> str:
    deadline = time.time() + timeout_seconds

    while time.time() < deadline:
        task_id = page.locator("#imageTaskId").input_value().strip()
        if task_id and task_id != previous_task_id:
            return task_id
        time.sleep(0.2)

    raise AssertionError("Не вдалося дочекатися нового ID завдання.")


def wait_for_image_task_success(page, task_id: str, timeout_seconds: int = 30) -> dict:
    deadline = time.time() + timeout_seconds

    while time.time() < deadline:
        response = page.request.get(f"http://127.0.0.1:8000/images/tasks/{task_id}")
        result = response.json()

        if result.get("task_id") == task_id and result.get("state") == "SUCCESS":
            page.locator("#imageTaskId").fill(task_id)
            page.locator("#checkImageTask").click()
            return result

        time.sleep(1)

    raise AssertionError("Завдання зображення не завершилося зі статусом SUCCESS вчасно.")


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1365, "height": 900})

        page.goto(DASHBOARD_URL)

        expect(page.get_by_role("heading", name="Панель керування FastAPI проєктом")).to_be_visible()
        expect(page.locator("#todoSubmitButton")).to_be_visible()
        expect(page.locator("#rabbitForm button[type='submit']")).to_be_visible()
        expect(page.locator("#smallImageForm button[type='submit']")).to_be_visible()
        expect(page.locator("#largeImageForm button[type='submit']")).to_be_visible()

        page.locator("#todoTitle").fill("Перевірка dashboard через Playwright")
        page.locator("#todoDescription").fill("Створено браузерною автоматизацією")
        page.locator("#todoSubmitButton").click()
        expect(page.locator("#todoList")).to_contain_text("Перевірка dashboard через Playwright")

        page.locator("#rabbitTask").fill("Перевірка RabbitMQ через Playwright")
        page.locator("#rabbitForm button[type='submit']").click()
        expect(page.locator("#rabbitResult")).to_contain_text("Завдання надіслано")

        page.locator("#uploadImageInput").set_input_files(str(UPLOAD_FIXTURE))
        page.locator("#uploadImageButton").click()
        expect(page.locator("#uploadResult")).to_contain_text("uploads/")
        expect(page.locator("#smallImagePath")).to_have_value(re.compile(r"^uploads/"))
        expect(page.locator("#largeImagePath")).to_have_value(re.compile(r"^uploads/"))

        page.locator("#smallImageForm button[type='submit']").click()
        small_task_id = wait_for_task_id(page)
        small_result = wait_for_image_task_success(page, small_task_id)
        assert small_result["result"]["type"] == "small"
        assert small_result["result"]["source"].startswith("uploads/")
        expect(page.locator("#processedImagePreview")).to_be_visible()

        page.locator("#sampleImageSelect").select_option(
            value=get_sample_option_value(page, "large_banner.jpg")
        )
        page.locator("#useSampleForLarge").click()
        page.locator("#largeWatermarkText").fill("Playwright MiBrend 2026")
        page.locator("#largeImageForm button[type='submit']").click()
        large_task_id = wait_for_task_id(page, previous_task_id=small_task_id)
        large_result = wait_for_image_task_success(page, large_task_id)
        assert large_result["result"]["type"] == "large"
        assert large_result["result"]["watermark"] == "Playwright MiBrend 2026"
        expect(page.locator("#processedImagePreview")).to_be_visible()

        page.screenshot(path="media/processed/playwright_dashboard_check.png", full_page=True)
        browser.close()

        print("Браузерна перевірка dashboard пройшла успішно.")
        print("Скриншот: media/processed/playwright_dashboard_check.png")


if __name__ == "__main__":
    main()
