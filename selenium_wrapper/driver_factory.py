import os

from selenium import webdriver
from selenium.webdriver.chrome.service import Service


class DriverFactory:
    ############################################################################
    # Browser methods
    ############################################################################
    def __init__(self, browser: str = "chrome", headless: bool = True, window_size: str = "1366,900"):
        self.browser = browser
        self.headless = headless
        self.window_size = window_size

    def start_browser(self):
        """Start a new browser with explicit waits only (implicit wait 0)."""
        driver = self._start_firefox() if self.browser == "firefox" else self._start_chrome()
        driver.implicitly_wait(0)
        return driver

    def _start_firefox(self):
        options = webdriver.FirefoxOptions()
        if self.headless:
            options.add_argument("-headless")
        width, height = self.window_size.split(",")
        options.add_argument(f"--width={width}")
        options.add_argument(f"--height={height}")
        return webdriver.Firefox(options=options)

    def _start_chrome(self):
        options = webdriver.ChromeOptions()
        if self.headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={self.window_size}")
        options.add_argument("--disable-dev-shm-usage")
        # Chrome's password manager: after a login with a known demo password ("secret_sauce") Chrome may open
        # its "password found in a data breach" dialog, which swallows the next clicks (Logout, Continue ...)
        # with no error. Playwright's browsers have it off; switch it off here too.
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        })
        if os.getenv("CI") or (hasattr(os, "geteuid") and os.geteuid() == 0):
            options.add_argument("--no-sandbox")  # needed in Docker/CI containers running as root
        driver_path = os.getenv("CHROMEDRIVER_PATH")
        if driver_path:  # optional: use a local chromedriver instead of Selenium Manager
            service = Service(driver_path, service_args=os.getenv("CHROMEDRIVER_ARGS", "").split())
            return webdriver.Chrome(options=options, service=service)
        return webdriver.Chrome(options=options)  # Selenium Manager downloads the matching driver
