"""behave hooks: settings, browser lifecycle, screenshots on failure.

Hook order per run:
  before_all
    -> before_feature -> (before_tag -> before_scenario -> before_step/after_step ... -> after_scenario) ...
  -> after_all
"""
import logging
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # makes Pages/, selenium_wrapper/ and utilities/ importable from steps

from Pages import Shop  # noqa: E402
from selenium_wrapper.driver_factory import DriverFactory  # noqa: E402
from selenium_wrapper.env_config import EnvConfig  # noqa: E402
from utilities.enum.account import Account  # noqa: E402
from utilities.Exceptions.framework_exceptions import ConfigError  # noqa: E402
from utilities.LoginStrategy.login_strategy import LoginStrategy  # noqa: E402
from utilities.Reporting.allure_environment import write_environment_properties  # noqa: E402,E501
from utilities.Reporting.html_report import install as install_html_report  # noqa: E402
from utilities.Setting.credentials_manager import CredentialsManager  # noqa: E402
from utilities.TestDataUtil.test_data import TestData  # noqa: E402

REPORTS = ROOT / "reports"
SCREENSHOTS = REPORTS / "screenshots"
ALLURE_RESULTS = REPORTS / "allure-results"
REQUIRED_ACCOUNTS = [Account.STANDARD.value, Account.LOCKED_OUT.value]  # the login scenarios use them always


def before_all(context):
    userdata = context.config.userdata
    # Settings: config/ENV_CONFIG.json (behave -D env=<name>), then -D key=value or an environment variable wins.
    env = EnvConfig(os.getenv("ENV") or userdata.get("env"))
    context.env_name = env.name
    context.base_url = env.get("base_url", os.getenv("BASE_URL") or userdata.get("base_url"))
    context.browser_name = env.get("browser", os.getenv("BROWSER") or userdata.get("browser"))
    context.headless = env.get("headless", os.getenv("HEADLESS") or userdata.get("headless")).lower() == "true"
    context.timeout = int(env.get("timeout", userdata.get("timeout")))
    context.driver_factory = DriverFactory(context.browser_name, context.headless, env.get("window_size"))
    context.products = TestData.products()  # same file in the Unit 2 repo
    # The Swag Labs demo accounts live in .env (git ignores it): never in a file that goes to GitHub.
    context.credentials = CredentialsManager(ROOT / ".env")
    # The account the shopping scenarios log in as: behave -D account=problem-user (default standard-user)
    context.account = os.getenv("ACCOUNT") or userdata.get("account", Account.STANDARD.value)
    if context.account not in Account.names():
        raise ConfigError(f"Unknown account {context.account!r}: use one of {Account.names()}")
    context.missing_account_variables = context.credentials.missing_variables(REQUIRED_ACCOUNTS + [context.account])
    context.login_strategy = LoginStrategy()  # one form login per account, then its cookie
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    write_environment_properties(ALLURE_RESULTS, {
        "Environment": context.env_name, "Base.URL": context.base_url, "Browser": context.browser_name,
        "Headless": context.headless, "Account": context.account, "Python": sys.version.split()[0],
    })
    # Page objects log every open/click/type and every timeout ("Element '...' not found").
    # behave captures this output and prints it under the failed scenario only.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    logging.getLogger("selenium").setLevel(logging.WARNING)  # keep Selenium's own HTTP chatter out
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    install_html_report(context)


def before_scenario(context, scenario):
    if context.missing_account_variables:  # every scenario logs in: say what to set instead of failing
        scenario.skip(f"Set {', '.join(context.missing_account_variables)} in .env "
                      f"(copy .env.example; the values are on the Swag Labs login page)")
        return
    # One fresh browser per scenario = clean localStorage = empty cart (independence);
    # the login itself comes back from the saved cookie (LoginStrategy).
    context.driver = context.driver_factory.new_driver()
    context.shop = Shop(context.driver, context.base_url, context.timeout)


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


def after_all(context):
    strategy = getattr(context, "login_strategy", None)
    if strategy is None:  # before_all stopped early, e.g. on a wrong -D env
        return
    logging.getLogger("LoginStrategy").info("Logins: %d through the form, %d from a saved cookie",
                                            strategy.form_logins, strategy.cookie_logins)
