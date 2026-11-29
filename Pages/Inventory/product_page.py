from selenium_wrapper.base_page import BasePage


class ProductPage(BasePage):
    URL_TEMPLATE = "/inventory-item.html?id={product_id}"

    ############################################################################
    # Product detail methods
    ############################################################################
    def open_product_page(self, product_id: int):
        """``product_id`` is the product's "id" in Inputs/products.json."""
        self.open_page(self.URL_TEMPLATE.format(product_id=product_id))

    def get_product_name(self) -> str:
        return self.get_element_text(self._name)

    def get_product_description(self) -> str:
        return self.get_element_text(self._description)

    def get_product_price(self) -> str:
        return self.get_element_text(self._price)

    ############################################################################
    # Add to cart methods
    ############################################################################
    def add_to_cart(self):
        self.click_element(self._add_button)

    # --- Locators -------------------------------------------------------------
    # Product details
    _name = "//*[@data-test='inventory-item-name']"
    _description = "//*[@data-test='inventory-item-desc']"
    _price = "//*[@data-test='inventory-item-price']"
    # Buttons
    _add_button = "//*[@data-test='add-to-cart']"
