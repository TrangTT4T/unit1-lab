import logging
import time

from utilities.Exceptions.framework_exceptions import LoginStateError

logger = logging.getLogger("LoginStrategy")


class LoginStrategy:
    ############################################################################
    # Login once, then reuse the cookie
    # Swag Labs keeps the login in the cookie "session-username", valid 10 minutes after the login.
    # The first scenario of an account logs in through the form; the next ones put the saved
    # cookies in their new browser and open the products page directly.
    ############################################################################
    MAX_AGE_SECONDS = 540  # renew after 9 minutes, before the cookie runs out

    def __init__(self):
        self._saved: dict[str, tuple[float, list[dict]]] = {}  # username -> (login time, cookies)
        self.form_logins = 0
        self.cookie_logins = 0

    def log_in(self, shop, account: dict):
        """Open the products page logged in as ``account``: saved cookies when still fresh, else the form."""
        if self._fresh_cookies(account["username"]):
            try:
                self.use_saved_login(shop, account["username"])
                return
            except LoginStateError as error:  # e.g. the shop changed its cookie: log in again, say why
                logger.warning("Saved login not accepted (%s): logging in through the form", error)
        self.login_with_form(shop, account)

    def login_with_form(self, shop, account: dict):
        """Log in through the login form and save the browser's cookies for the next scenarios."""
        shop.login.open_page()
        shop.login.login_and_wait_for_products(account["username"], account["password"])
        self._saved[account["username"]] = (time.monotonic(), shop.login.driver.get_cookies())
        self.form_logins += 1

    def use_saved_login(self, shop, username: str):
        """Add the saved cookies to this browser and open the products page with them."""
        shop.login.open_page()  # a cookie can only be added for the site the browser is on
        for cookie in self._saved[username][1]:
            shop.login.driver.add_cookie(cookie)
        shop.inventory.open_page()
        shop.inventory.verify_products_page_is_open()
        self.cookie_logins += 1

    def _fresh_cookies(self, username: str) -> bool:
        saved = self._saved.get(username)
        return bool(saved) and time.monotonic() - saved[0] < self.MAX_AGE_SECONDS
