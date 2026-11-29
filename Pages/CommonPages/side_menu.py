from selenium_wrapper.base_page import BasePage


class SideMenu(BasePage):
    ############################################################################
    # Menu methods
    ############################################################################
    def logout(self):
        """Open the menu, click Logout and wait for the login page."""
        self.click_element(self._menu_button)
        self.click_element(self._logout_link)
        self.wait_until(self.is_login_page_url, "Logout did not return to the login page")

    def is_login_page_url(self, driver) -> bool:
        """True when the address is the root of the shop, where the login page is."""
        return driver.current_url.rstrip("/") == self.base_url

    def reset_app_state(self):
        """Open the menu, click Reset App State (empties the cart) and close the menu."""
        self.click_element(self._menu_button)
        self.click_element(self._reset_link)
        self.click_element(self._close_menu_button)

    # --- Locators -------------------------------------------------------------
    _menu_button = "//*[@id='react-burger-menu-btn']"
    _close_menu_button = "//*[@id='react-burger-cross-btn']"
    _logout_link = "//*[@data-test='logout-sidebar-link']"
    _reset_link = "//*[@data-test='reset-sidebar-link']"
