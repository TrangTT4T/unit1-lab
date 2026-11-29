"""Page objects: one class per file, grouped by area of the shop; locators at the bottom of each class."""
from .Cart.cart_page import CartPage
from .Checkout.checkout_complete_page import CheckoutCompletePage
from .Checkout.checkout_information_page import CheckoutInformationPage
from .Checkout.checkout_overview_page import CheckoutOverviewPage
from .CommonPages.header import Header
from .CommonPages.side_menu import SideMenu
from .Inventory.inventory_page import InventoryPage
from .Inventory.product_page import ProductPage
from .Login.login_page import LoginPage
from .shop import Shop

__all__ = [
    "CartPage", "CheckoutCompletePage", "CheckoutInformationPage", "CheckoutOverviewPage",
    "Header", "SideMenu", "InventoryPage", "ProductPage", "LoginPage", "Shop",
]
