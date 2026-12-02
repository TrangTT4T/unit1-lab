from selenium_wrapper.base_page import BasePage


class CartPage(BasePage):
    path = "/cart.html"

    ############################################################################
    # Cart line methods
    ############################################################################
    def get_product_names(self) -> list[str]:
        """The names of the products in the cart (empty list for an empty cart)."""
        self.find_element(self._cart_list)
        return self.get_all_texts(self._item_names)

    def remove_product_from_cart(self, product_name: str):
        self.click_element(self._remove_button.format(product_name))

    ############################################################################
    # Checkout methods
    ############################################################################
    def click_checkout(self):
        self.click_element(self._checkout_button)
        self.wait_until_url_contains("/checkout-step-one.html")

    # --- Locators -------------------------------------------------------------
    # Cart items. .format(product_name): the line whose name is exactly product_name
    _cart_list = "//*[@data-test='cart-list']"
    _item_names = "//*[@data-test='cart-list']//*[@data-test='inventory-item-name']"
    _remove_button = ("//*[@data-test='cart-list']//*[@data-test='inventory-item'][.//*[normalize-space()='{}']]"
                      "//button[normalize-space()='Remove']")
    # Cart buttons
    _checkout_button = "//*[@data-test='checkout']"
