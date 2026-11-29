from selenium_wrapper.base_page import BasePage


class CheckoutOverviewPage(BasePage):
    path = "/checkout-step-two.html"

    ############################################################################
    # Order summary methods
    ############################################################################
    def get_item_total(self) -> str:
        """The line "Item total: $..." (the sum of the prices, without tax)."""
        return self.get_element_text(self._item_total)

    def get_tax(self) -> str:
        """The line "Tax: $..."."""
        return self.get_element_text(self._tax)

    def get_total(self) -> str:
        """The line "Total: $..." (item total + tax)."""
        return self.get_element_text(self._total)

    def click_finish(self):
        self.click_element(self._finish_button)
        self.wait_until_url_contains("/checkout-complete.html")

    # --- Locators -------------------------------------------------------------
    # Price total
    _item_total = "//*[@data-test='subtotal-label']"
    _tax = "//*[@data-test='tax-label']"
    _total = "//*[@data-test='total-label']"
    _finish_button = "//*[@data-test='finish']"
