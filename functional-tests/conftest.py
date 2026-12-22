import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")
SELENIUM_URL = os.getenv("SELENIUM_URL", "http://localhost:4444/wd/hub")
SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    if SELENIUM_URL == "local":  # use the browser installed on this computer or in this container
        options.add_argument("--no-sandbox")  # needed to run Chromium inside a container
        options.add_argument("--disable-dev-shm-usage")
        if os.getenv("CHROME_BIN"):
            options.binary_location = os.environ["CHROME_BIN"]
        drv = webdriver.Chrome(options=options, service=Service(os.getenv("CHROMEDRIVER")))
        drv.implicitly_wait(5)
        yield drv
        drv.quit()
        return
    last_error = None
    for _ in range(20):  # the browser container can take a few seconds to accept sessions
        try:
            drv = webdriver.Remote(command_executor=SELENIUM_URL, options=options)
            break
        except Exception as exc:
            last_error = exc
            time.sleep(3)
    else:
        raise RuntimeError(f"could not start a browser session: {last_error}")
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot of the browser whenever a test fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            path = os.path.join(SCREENSHOT_DIR, f"{item.name}.png")
            drv.save_screenshot(path)
            print(f"Screenshot saved: {path}")
