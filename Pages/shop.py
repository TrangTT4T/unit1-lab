from .Cart.cart_page import CartPage
from .Checkout.checkout_complete_page import CheckoutCompletePage
from .Checkout.checkout_information_page import CheckoutInformationPage
from .Checkout.checkout_overview_page import CheckoutOverviewPage
from .CommonPages.header import Header
from .CommonPages.side_menu import SideMenu
from .Inventory.inventory_page import InventoryPage
from .Inventory.product_page import ProductPage
from .Login.login_page import LoginPage


class Shop:
    ############################################################################
    # Page objects of one scenario
    # Built in before_scenario as context.shop: steps use context.shop.cart, context.shop.header ...
    ############################################################################
    def __init__(self, driver, base_url: str, timeout: int):
        pages = (driver, base_url, timeout)
        self.header = Header(*pages)
        self.menu = SideMenu(*pages)
        self.login = LoginPage(*pages)
        self.inventory = InventoryPage(*pages)
        self.product = ProductPage(*pages)
        self.cart = CartPage(*pages)
        self.checkout_information = CheckoutInformationPage(*pages)
        self.checkout_overview = CheckoutOverviewPage(*pages)
        self.checkout_complete = CheckoutCompletePage(*pages)
