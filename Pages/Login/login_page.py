from selenium_wrapper.base_page import BasePage


class LoginPage(BasePage):
    path = "/"

    ############################################################################
    # Login methods
    ############################################################################
    def login(self, username: str, password: str):
        self.type_text(self._username, username)
        self.type_text(self._password, password, secret=True)
        self.click_element(self._login_button)

    def login_and_wait_for_products(self, username: str, password: str):
        self.login(username, password)
        self.wait_until_url_contains("/inventory.html")

    def is_login_form_shown(self) -> bool:
        """Wait until the login form is visible."""
        self.element_should_be_visible(self._login_button, "The login form is not shown")
        return True

    def get_error_message(self) -> str:
        """The red error under the form, e.g. "Epic sadface: Username is required"."""
        return self.get_element_text(self._error)

    # --- Locators -------------------------------------------------------------
    # Login form
    _username = "//*[@data-test='username']"
    _password = "//*[@data-test='password']"
    _login_button = "//*[@data-test='login-button']"
    _error = "//*[@data-test='error']"
