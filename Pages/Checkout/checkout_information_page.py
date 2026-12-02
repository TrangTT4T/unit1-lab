from selenium_wrapper.base_page import BasePage


class CheckoutInformationPage(BasePage):
    path = "/checkout-step-one.html"

    ############################################################################
    # Information form methods
    ############################################################################
    def fill_customer_information(self, first_name: str, last_name: str, postal_code: str):
        """Type the three fields (an empty string leaves a field empty) and click Continue."""
        self.type_text(self._first_name, first_name)
        self.type_text(self._last_name, last_name)
        self.type_text(self._postal_code, postal_code)
        self.click_element(self._continue_button)

    def get_error_message(self) -> str:
        """The red error above the buttons, e.g. "Error: First Name is required"."""
        return self.get_element_text(self._error)

    # --- Locators -------------------------------------------------------------
    # Information form
    _first_name = "//*[@data-test='firstName']"
    _last_name = "//*[@data-test='lastName']"
    _postal_code = "//*[@data-test='postalCode']"
    _continue_button = "//*[@data-test='continue']"
    _error = "//*[@data-test='error']"
