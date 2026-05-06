"""
Браузерна smoke-перевірка панелі керування FastAPI.

Запускайте після старту Docker Compose:
    python tests/browser_dashboard_check.py
"""

from __future__ import annotations

import time

from playwright.sync_api import expect, sync_playwright


DASHBOARD_URL = "http://127.0.0.1:8000/dashboard"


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
            page.get_by_role("button", name="Перевірити статус").click()
            return result

        time.sleep(1)

    raise AssertionError("Завдання зображення не завершилося зі статусом SUCCESS вчасно.")


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1365, "height": 900})

        page.goto(DASHBOARD_URL)

        expect(page.get_by_role("heading", name="Панель керування проєктом FastAPI")).to_be_visible()
        expect(page.get_by_role("button", name="Створити завдання")).to_be_visible()
        expect(page.get_by_role("button", name="Надіслати в RabbitMQ")).to_be_visible()
        expect(page.get_by_role("button", name="Надіслати мале зображення")).to_be_visible()
        expect(page.get_by_role("button", name="Надіслати велике зображення")).to_be_visible()

        page.locator("#todoTitle").fill("Перевірка dashboard через Playwright")
        page.locator("#todoDescription").fill("Створено браузерною автоматизацією")
        page.get_by_role("button", name="Створити завдання").click()
        expect(page.locator("#todoList")).to_contain_text("Перевірка dashboard через Playwright")

        page.locator("#rabbitTask").fill("Перевірка RabbitMQ через Playwright")
        page.get_by_role("button", name="Надіслати в RabbitMQ").click()
        expect(page.locator("#rabbitResult")).to_contain_text("Завдання надіслано")

        page.locator("#sampleImageSelect").select_option(
            value=get_sample_option_value(page, "small_landscape.jpg")
        )
        page.get_by_role("button", name="Використати для малого").click()
        page.get_by_role("button", name="Надіслати мале зображення").click()
        small_task_id = wait_for_task_id(page)
        small_result = wait_for_image_task_success(page, small_task_id)
        assert small_result["result"]["type"] == "small"
        expect(page.locator("#processedImagePreview")).to_be_visible()

        page.locator("#sampleImageSelect").select_option(
            value=get_sample_option_value(page, "large_banner.jpg")
        )
        page.get_by_role("button", name="Використати для великого").click()
        page.locator("#largeWatermarkText").fill("Playwright MiBrend 2026")
        page.get_by_role("button", name="Надіслати велике зображення").click()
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
