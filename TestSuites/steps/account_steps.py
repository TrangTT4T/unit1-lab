from behave import then, when

from Pages import InventoryPage
from utilities.enum.account import Account
from utilities.TestDataUtil.test_data import TestData


@when('the customer logs in as "{account_name}"')
def log_in_as(context, account_name):
    """Log in through the form: a demo account from .env, or a made-up login (unknown-user, wrong-password ...)."""
    standard_user = context.credentials.get_account(Account.STANDARD.value)
    account = TestData.made_up_login(account_name, standard_user) or context.credentials.get_account(account_name)
    context.shop.login.log_in(account["username"], account["password"])


@when("the customer logs in with the account of this run")
def log_in_with_chosen_account(context):
    log_in_as(context, context.account)


@when("the customer logs out")
def log_out(context):
    context.shop.menu.log_out()


@then("the products page should be shown")
def verify_products_page_shown(context):
    context.shop.inventory.wait_until_url_contains(InventoryPage.path)
    title = context.shop.header.get_page_title()
    assert title == "Products", f"Title is {title!r}, expected 'Products'"


@then('the login error should be "{error}"')
def verify_login_error(context, error):
    actual = context.shop.login.get_error_message()
    assert actual == error, f"Login error is {actual!r}, expected {error!r}"


@then("the login form should be shown")
def verify_login_form_shown(context):
    assert context.shop.login.is_login_form_shown()
