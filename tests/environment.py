"""behave hooks: browser lifecycle, tag handling, screenshots on failure.

Hook order per run:
  before_all -> (before_feature -> (before_tag -> before_scenario -> before_step/after_step ... -> after_scenario) ...) -> after_all
"""
import json
import logging
import os
import re
from pathlib import Path
import sys

from dotenv import load_dotenv
from selenium import webdriver

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # makes pages/ and helper_utility/ importable from steps

REPORTS = ROOT / "reports"
SCREENSHOTS = REPORTS / "screenshots"
ACCOUNT_VARIABLES = ("SWAG_USERNAME", "SWAG_LOCKED_OUT_USERNAME", "SWAG_PASSWORD")


def _make_driver(browser: str, headless: bool):
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        return webdriver.Firefox(options=options)
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    options.add_argument("--disable-dev-shm-usage")
    if os.getenv("CI") or (hasattr(os, "geteuid") and os.geteuid() == 0):
        options.add_argument("--no-sandbox")  # needed in Docker/CI containers running as root
    driver_path = os.getenv("CHROMEDRIVER_PATH")
    if driver_path:  # optional: use a local chromedriver instead of Selenium Manager
        from selenium.webdriver.chrome.service import Service
        service = Service(driver_path, service_args=os.getenv("CHROMEDRIVER_ARGS", "").split())
        return webdriver.Chrome(options=options, service=service)
    return webdriver.Chrome(options=options)  # Selenium Manager downloads the matching driver


def before_all(context):
    userdata = context.config.userdata
    context.base_url = os.getenv("BASE_URL", userdata.get("base_url", "https://www.saucedemo.com"))
    context.browser_name = os.getenv("BROWSER", userdata.get("browser", "chrome"))
    context.headless = os.getenv("HEADLESS", userdata.get("headless", "true")).lower() == "true"
    context.timeout = int(userdata.get("timeout", "10"))
    with open(ROOT / "dataset" / "products.json", encoding="utf-8") as fh:  # same file in the Unit 2 repo
        context.products = json.load(fh)["products"]
    # The Swag Labs demo accounts live in .env (git ignores it): never in a file that goes to GitHub.
    load_dotenv(ROOT / ".env")
    context.missing_account_variables = [name for name in ACCOUNT_VARIABLES if not os.getenv(name)]
    password = os.getenv("SWAG_PASSWORD", "")
    context.accounts = {
        "standard-user": {"username": os.getenv("SWAG_USERNAME", ""), "password": password},
        "locked-out-user": {"username": os.getenv("SWAG_LOCKED_OUT_USERNAME", ""), "password": password},
    }
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    # Page objects log every open/click/type and every timeout ("Element '...' not found").
    # behave captures this output and prints it under the failed scenario only.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("selenium").setLevel(logging.WARNING)  # keep Selenium's own HTTP chatter out
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    from html_report import install
    install(context)


def before_scenario(context, scenario):
    if context.missing_account_variables:  # every scenario logs in: say what to set instead of failing
        scenario.skip(f"Set {', '.join(context.missing_account_variables)} in .env "
                      f"(copy .env.example; the values are on the Swag Labs login page)")
        return
    # One fresh browser per scenario = clean cookies and localStorage = logged out, empty cart (independence).
    context.driver = _make_driver(context.browser_name, context.headless)
    context.driver.implicitly_wait(0)  # explicit waits only


def after_step(context, step):
    if step.status == "failed" and getattr(context, "driver", None):
        name = re.sub(r"[^\w-]+", "_", f"{context.scenario.name}_{step.name}")[:120]
        path = SCREENSHOTS / f"{name}.png"
        context.driver.save_screenshot(str(path))
        try:  # attach to the Allure report when allure-behave is the formatter
            import allure
            allure.attach.file(str(path), name="failure", attachment_type=allure.attachment_type.PNG)
        except Exception:
            pass


def after_scenario(context, scenario):
    driver = getattr(context, "driver", None)
    if driver:
        driver.quit()
        context.driver = None
