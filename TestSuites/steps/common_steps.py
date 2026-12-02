from behave import given, when

from utilities.TestDataUtil.test_data import TestData


@given("the customer is on the login page")
def open_login_page(context):
    context.shop.login.open_page()


@given("the customer is logged in")
def log_in_as_chosen_account(context):
    """Log in as the account of this run (behave -D account=<name>): the form once, then its saved cookie."""
    context.login_strategy.ensure_logged_in(context.shop, context.credentials.get_account(context.account))


@when('the customer opens the product page of "{name}"')
def open_product_page(context, name):
    TestData.get_product(context.products, name)  # fails early with a clear message for an unknown name
    context.shop.inventory.open_product_page(name)
