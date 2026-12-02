from selenium.webdriver.support import expected_conditions as EC

from selenium_wrapper.base_page import BasePage


class Header(BasePage):
    ############################################################################
    # Header methods
    ############################################################################
    def get_cart_badge_count(self) -> int:
        """The number on the cart icon, 0 when the cart is empty (the badge is then absent)."""
        badges = self.find_elements(self._cart_badge)
        return int(badges[0].text) if badges else 0

    def wait_until_cart_badge_shows(self, count: int):
        """Wait until the cart icon shows ``count`` (0: no badge)."""
        if count == 0:
            self.wait_until(EC.invisibility_of_element_located(self._finder.to_selenium_locator(self._cart_badge)),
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

    # --- Locators -------------------------------------------------------------
    _page_title = "//*[@data-test='title']"
    _cart_link = "//*[@data-test='shopping-cart-link']"
    _cart_badge = "//*[@data-test='shopping-cart-badge']"
