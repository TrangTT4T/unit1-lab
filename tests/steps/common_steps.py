from behave import given, when
from pages import InventoryPage, LoginPage
from helper_utility.helpers import Helper


@given("the customer is on the login page")
def open_login_page(context):
    Helper.create_page_object(context, LoginPage).open_page()


@given("the customer is logged in")
def log_in_as_standard_user(context):
    standard_user = Helper.get_account(context, "standard-user")
    login = Helper.create_page_object(context, LoginPage)
    login.open_page()
    login.login_and_wait_for_products(standard_user["username"], standard_user["password"])


@when('the customer opens the product page of "{name}"')
def open_product_page(context, name):
    Helper.get_product_from_dataset(context, name)  # fails early with a clear message for an unknown name
    Helper.create_page_object(context, InventoryPage).open_product_page(name)
