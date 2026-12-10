
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-proxy-server")
    options.add_argument("--disable-features=HttpsUpgrades,HttpsFirstModeV2")

    browser = webdriver.Remote(
        command_executor=os.getenv(
            "SELENIUM_REMOTE_URL",
            "http://selenium:4444/wd/hub",
        ),
        options=options,
    )

    yield browser
    browser.quit()


def test_homepage_loads(driver):
    app_url = os.getenv("APP_URL", "http://172.18.0.3:5000")

    driver.get(app_url)

    assert driver.title == "TaskFlow - Task Manager"
    assert "TaskFlow" in driver.find_element(By.TAG_NAME, "h1").text


def test_add_task(driver):
    app_url = os.getenv("APP_URL", "http://172.18.0.3:5000")

    driver.get(app_url)

    task_input = driver.find_element(By.NAME, "title")
    task_input.send_keys("Selenium Test Task")

    driver.find_element(
        By.CSS_SELECTOR,
        "button[type='submit']",
    ).click()

    WebDriverWait(driver, 10).until(
        lambda browser: "Selenium Test Task"
        in browser.find_element(By.TAG_NAME, "body").text
    )

    assert "Selenium Test Task" in driver.find_element(
        By.TAG_NAME,
        "body",
    ).text
