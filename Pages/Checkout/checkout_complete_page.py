from selenium_wrapper.base_page import BasePage


class CheckoutCompletePage(BasePage):
    path = "/checkout-complete.html"

    ############################################################################
    # Confirmation methods
    ############################################################################
    def get_confirmation_message(self) -> str:
        """The confirmation heading, "Thank you for your order!"."""
        return self.get_element_text(self._complete_header)

    # --- Locators -------------------------------------------------------------
    # Confirmation
    _complete_header = "//*[@data-test='complete-header']"
