"""behave hooks: browser lifecycle, tag handling, screenshots on failure.

Hook order per run:
  before_all -> (before_feature -> (before_tag -> before_scenario -> before_step/after_step ... -> after_scenario) ...) -> after_all
"""
import json
import logging
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from selenium import webdriver

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # makes pages/ and helper_utility/ importable from steps

REPORTS = ROOT / "reports"
SCREENSHOTS = REPORTS / "screenshots"
# Every Swag Labs demo account (listed on its login page) and the .env variable that holds its username.
ACCOUNT_VARIABLES = {
    "standard-user": "SWAG_USERNAME",
    "locked-out-user": "SWAG_LOCKED_OUT_USERNAME",
    "problem-user": "SWAG_PROBLEM_USERNAME",
    "performance-glitch-user": "SWAG_PERFORMANCE_GLITCH_USERNAME",
    "error-user": "SWAG_ERROR_USERNAME",
    "visual-user": "SWAG_VISUAL_USERNAME",
}
REQUIRED_ACCOUNTS = ("standard-user", "locked-out-user")  # used by the login scenarios whatever the account is


def _make_driver(browser: str, headless: bool, download_dir: Path):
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
    # Chrome's password manager: after a login with a known demo password ("secret_sauce") Chrome may open
    # its "password found in a data breach" dialog, which swallows the next clicks (Logout, Continue ...)
    # with no error. Playwright's browsers have it off; switch it off here too.
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
        # Downloads (the PDF receipt) go to this scenario's own folder, without a "Save as" prompt.
        "download.default_directory": str(download_dir),
        "download.prompt_for_download": False,
    })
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
    # The account the shopping scenarios log in as: behave -D account=problem-user (default standard-user)
    context.account = os.getenv("ACCOUNT", userdata.get("account", "standard-user"))
    if context.account not in ACCOUNT_VARIABLES:
        raise ValueError(f"Unknown account {context.account!r}: use one of {sorted(ACCOUNT_VARIABLES)}")
    needed = sorted({*REQUIRED_ACCOUNTS, context.account})
    context.missing_account_variables = [ACCOUNT_VARIABLES[name] for name in needed
                                         if not os.getenv(ACCOUNT_VARIABLES[name])]
    context.missing_account_variables += [] if os.getenv("SWAG_PASSWORD") else ["SWAG_PASSWORD"]
    password = os.getenv("SWAG_PASSWORD", "")
    context.accounts = {name: {"username": os.getenv(variable, ""), "password": password}
                        for name, variable in ACCOUNT_VARIABLES.items()}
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
    context.download_dir = Path(tempfile.mkdtemp(prefix="swag-downloads-"))  # an empty folder per scenario
    context.driver = _make_driver(context.browser_name, context.headless, context.download_dir)
    context.driver.implicitly_wait(0)  # explicit waits only


def after_step(context, step):
    if step.status in ("failed", "error") and getattr(context, "driver", None):  # error: an exception, e.g. a timeout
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
    if getattr(context, "download_dir", None):
        shutil.rmtree(context.download_dir, ignore_errors=True)
        context.download_dir = None
