from behave import then, when
from pages import InventoryPage, LoginPage
from helper_utility.helpers import Helper


@when('the customer logs in as "{account_name}"')
def log_in_as(context, account_name):
    account = Helper.get_account(context, account_name)
    Helper.create_page_object(context, LoginPage).login(account["username"], account["password"])


@when("the customer logs in with the account of this run")
def log_in_with_chosen_account(context):
    log_in_as(context, context.account)


@when("the customer logs out")
def log_out(context):
    Helper.create_page_object(context, InventoryPage).logout()


@then("the products page should be shown")
def verify_products_page_shown(context):
    inventory = Helper.create_page_object(context, InventoryPage)
    inventory.wait_until_url_contains(InventoryPage.path)
    assert inventory.get_page_title() == "Products", f"Title is {inventory.get_page_title()!r}, expected 'Products'"


@then('the login error should be "{error}"')
def verify_login_error(context, error):
    actual = Helper.create_page_object(context, LoginPage).get_error_message()
    assert actual == error, f"Login error is {actual!r}, expected {error!r}"


@then("the login form should be shown")
def verify_login_form_shown(context):
    assert Helper.create_page_object(context, LoginPage).is_login_form_shown()
