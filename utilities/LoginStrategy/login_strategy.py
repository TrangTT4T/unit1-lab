import logging
import time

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

    def ensure_logged_in(self, shop, account: dict):
        """Open the products page logged in as ``account``: saved cookies when still fresh, else the form."""
        if self._has_fresh_cookies(account["username"]):
            if self.log_in_with_saved_cookies(shop, account["username"]):
                return
            # e.g. the shop changed its cookie: log in again, and say why
            logger.warning("Saved login not accepted (now %s): logging in through the form",
                           shop.login.driver.current_url)
        self.log_in_with_form(shop, account)

    def log_in_with_form(self, shop, account: dict):
        """Log in through the login form and save the browser's cookies for the next scenarios."""
        shop.login.open_page()
        shop.login.log_in_and_wait_for_products_page(account["username"], account["password"])
        self._saved[account["username"]] = (time.monotonic(), shop.login.driver.get_cookies())
        self.form_logins += 1

    def log_in_with_saved_cookies(self, shop, username: str) -> bool:
        """Add the saved cookies to this browser and open the products page with them.
        :return: False when the shop does not accept them and shows the login page instead
        """
        shop.login.open_page()  # a cookie can only be added for the site the browser is on
        for cookie in self._saved[username][1]:
            shop.login.driver.add_cookie(cookie)
        shop.inventory.open_page()
        if not shop.inventory.is_products_page_open():
            return False
        self.cookie_logins += 1
        return True

    def _has_fresh_cookies(self, username: str) -> bool:
        saved = self._saved.get(username)
        return bool(saved) and time.monotonic() - saved[0] < self.MAX_AGE_SECONDS
