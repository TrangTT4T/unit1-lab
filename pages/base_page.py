import logging
import re
from functools import partial
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from helper_utility.helpers import Helper


class BasePage:
    MONEY_PATTERN = re.compile(r"\$\s?([\d,]+\.\d{2})")  # a text pattern, not a locator

    def __init__(self, driver, base_url: str, timeout: int = 10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.logger = logging.getLogger(type(self).__name__)  # behave shows these lines when a step fails
        self._helper = Helper()  # reads locators: locator string -> (By, criteria)

    ############################################################################
    # Data helpers (no browser needed)
    ############################################################################
    @staticmethod
    def money_to_float(text: str) -> float:
        """
        :param text: text with a $ amount in it, e.g. "Item total: $29.99"
        :return: the amount as a float
        """
        match = BasePage.MONEY_PATTERN.search(text)
        if not match:
            raise ValueError(f"No $ amount found in: {text!r}")
        return float(match.group(1).replace(",", ""))

    ############################################################################
    # Navigation methods
    ############################################################################
    def open_page(self, path: str | None = None):
        """Go to ``path`` on the shop
        :param path: path name after the domain
        """
        target = path if path is not None else getattr(self.__class__, "path", "")
        url = f"{self.base_url}/{str(target).lstrip('/')}"
        self.logger.info("Open %s", url)
        self.driver.get(url)

    def wait_until_url_contains(self, fragment: str, timeout: int | None = None):
        """Wait until the address contains ``fragment``, for example "/cart.html".

        Swag Labs is a single-page app: a click changes the address without loading a new page,
        so the pages wait for the address, not for a page load.
        """
        self.wait_until(
            EC.url_contains(fragment),
            f"URL never contained {fragment!r} (now {self.driver.current_url})",
            timeout,
        )

    ############################################################################
    # Locator methods
    ############################################################################
    def find_element(self, locator: str, timeout: int | None = None):
        """
        :param locator: locator string
        :param timeout: seconds
        :return: the WebElement
        """
        return self.wait_until(
            EC.presence_of_element_located(self._helper.by_locator(locator)),
            f"Element {locator!r} not found",
            timeout,
        )

    def find_elements(self, locator: str) -> list:
        """
        :param locator: locator string
        :return: list of WebElements
        """
        return self.driver.find_elements(*self._helper.by_locator(locator))

    def is_element_present(self, locator: str, driver=None) -> bool:
        return bool(self.find_elements(locator))

    ############################################################################
    # Action methods
    ############################################################################
    def click_element(self, locator: str, timeout: int | None = None):
        """Wait until the element is visible and enabled, then click it.
        :param locator: XPath locator
        :param timeout: seconds; default is the page timeout
        """
        self.logger.info("Click %s", locator)
        self.wait_until(EC.element_to_be_clickable(self._helper.by_locator(locator)),
                        f"Element {locator!r} never became clickable", timeout).click()

    def type_text(self, locator: str, text: str, clear: bool = True, secret: bool = False):
        """Type ``text`` into a field
        :param locator: XPath locator of the input
        :param text: text to type
        :param clear: empty the field first
        :param secret: if password the log will show *** instead of the text
        :return: the input element
        """
        self.logger.info("Type %r into %s", "***" if secret else text, locator)
        element = self.find_element(locator)
        if clear:
            element.clear()
        element.send_keys(text)
        return element

    def select_option(self, locator: str, label: str):
        """Choose the option with the visible text ``label`` in a drop-down list."""
        self.logger.info("Select %r in %s", label, locator)
        Select(self.find_element(locator)).select_by_visible_text(label)

    ############################################################################
    # Wait and read methods
    ############################################################################
    def wait_until(self, condition, message: str, timeout: int | None = None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        try:
            return wait.until(condition, message)
        except TimeoutException:
            if message:
                self.logger.error(message)
            raise

    def get_element_text(self, locator: str) -> str:
        """Waits until the element shows text."""
        return self.wait_until(
            partial(self.first_match_text_if_shown, locator),
            f"Element {locator!r} never showed any text",
        )

    def first_match_text_if_shown(self, locator: str, driver=None) -> str | bool:
        try:
            elements = self.find_elements(locator)
            return elements[0].text.strip() if elements else False
        except StaleElementReferenceException:
            return False

    def get_texts(self, locator: str) -> list[str]:
        """The text of every element matching ``locator``, in page order."""
        return [element.text.strip() for element in self.find_elements(locator)]

    def is_element_visible(self, locator: str, timeout: int = 0) -> bool:
        """True when the element is visible
        :param locator: XPath locator
        :param timeout: timeout wait
        :return: True or False
        """
        try:
            self.wait_until(EC.visibility_of_element_located(self._helper.by_locator(locator)), "", timeout)
        except TimeoutException:
            self.logger.info("Element %s is not visible", locator)
            return False
        return True

    ############################################################################
    # Check methods element contain or display
    ############################################################################
    def element_should_be_visible(self, locator: str, error_msg: str | None = None):
        if not self.is_element_visible(locator, self.timeout):
            raise AssertionError(error_msg or f"Element {locator!r} is not visible")

    def element_should_have_text(self, locator: str, text: str, error_msg: str | None = None):
        """Wait until the element's text is exactly ``text``."""
        try:
            self.wait_until(partial(self.element_text_is, locator, text), "")
        except TimeoutException:
            actual = self.first_match_text_if_shown(locator) or "<no element>"
            raise AssertionError(error_msg or f"Element {locator!r} shows {actual!r}, expected {text!r}")

    def element_text_is(self, locator: str, text: str, driver=None) -> bool:
        return self.first_match_text_if_shown(locator) == text

    ############################################################################
    # Header methods
    ############################################################################
    def get_cart_badge_count(self) -> int:
        """The number on the cart icon, 0 when the cart is empty (the badge is then absent)."""
        badges = self.find_elements(self._cart_badge)
        return int(badges[0].text) if badges else 0

    def cart_badge_should_show(self, count: int):
        """Wait until the cart icon shows ``count`` (0: no badge)."""
        if count == 0:
            self.wait_until(EC.invisibility_of_element_located(self._helper.by_locator(self._cart_badge)),
                            "The cart badge is still shown")
        else:
            self.element_should_have_text(self._cart_badge, str(count))

    def open_cart(self):
        """Click the cart icon, unless the cart page is already open (a second click re-renders the list)."""
        if "/cart.html" in self.driver.current_url:
            return
        self.click_element(self._cart_link)
        self.wait_until_url_contains("/cart.html")

    def get_page_title(self) -> str:
        """The title under the header, e.g. "Products", "Your Cart"."""
        return self.get_element_text(self._page_title)

    ############################################################################
    # Menu methods
    ############################################################################
    def logout(self):
        self.click_element(self._menu_button)
        self.click_element(self._logout_link)
        self.wait_until(self.is_login_page_url, "Logout did not return to the login page")

    def is_login_page_url(self, driver) -> bool:
        """True when the address is the root of the shop, where the login page is."""
        return driver.current_url.rstrip("/") == self.base_url

    def reset_app_state(self):
        self.click_element(self._menu_button)
        self.click_element(self._reset_link)
        self.click_element(self._close_menu_button)

    # --- Locators -------------------------------------------------------------
    # Header
    _page_title = "//*[@data-test='title']"
    _cart_link = "//*[@data-test='shopping-cart-link']"
    _cart_badge = "//*[@data-test='shopping-cart-badge']"
    # Side menu
    _menu_button = "//*[@id='react-burger-menu-btn']"
    _close_menu_button = "//*[@id='react-burger-cross-btn']"
    _logout_link = "//*[@data-test='logout-sidebar-link']"
    _reset_link = "//*[@data-test='reset-sidebar-link']"
