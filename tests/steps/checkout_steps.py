from behave import then, when
from pages import CartPage, CheckoutCompletePage, CheckoutInformationPage, CheckoutOverviewPage
from helper_utility.helpers import Helper

FORM_FIELDS = {"first name": "first_name", "last name": "last_name", "postal code": "postal_code"}


def start_checkout(context, customer: dict):
    """Open the cart, click Checkout and fill in ``customer`` (first_name, last_name, postal_code)."""
    cart = Helper.create_page_object(context, CartPage)
    cart.open_cart()
    cart.click_checkout()
    Helper.create_page_object(context, CheckoutInformationPage).fill_information(
        customer["first_name"], customer["last_name"], customer["postal_code"])


@when("the customer checks out as a new customer")
def check_out_as_new_customer(context):
    start_checkout(context, Helper.random_checkout_information())  # made up for every run
    Helper.create_page_object(context, CheckoutOverviewPage).wait_until_url_contains(CheckoutOverviewPage.path)


@when("the customer checks out without a {field}")
def check_out_without_field(context, field):
    customer = Helper.random_checkout_information()
    customer[FORM_FIELDS[field]] = ""
    start_checkout(context, customer)


@when("the customer finishes the order")
def finish_order(context):
    Helper.create_page_object(context, CheckoutOverviewPage).click_finish()


@then('the item total should be "{amount}"')
def verify_item_total(context, amount):
    actual = Helper.create_page_object(context, CheckoutOverviewPage).get_item_total()
    assert actual == f"Item total: {amount}", f"Found {actual!r}, expected 'Item total: {amount}'"


@then('the tax should be "{amount}"')
def verify_tax(context, amount):
    actual = Helper.create_page_object(context, CheckoutOverviewPage).get_tax()
    assert actual == f"Tax: {amount}", f"Found {actual!r}, expected 'Tax: {amount}'"


@then('the total should be "{amount}"')
def verify_total(context, amount):
    actual = Helper.create_page_object(context, CheckoutOverviewPage).get_total()
    assert actual == f"Total: {amount}", f"Found {actual!r}, expected 'Total: {amount}'"


@then('the confirmation "{text}" should be shown')
def verify_confirmation(context, text):
    actual = Helper.create_page_object(context, CheckoutCompletePage).get_confirmation_header()
    assert actual == text, f"Confirmation is {actual!r}, expected {text!r}"


@then('the checkout error should be "{error}"')
def verify_checkout_error(context, error):
    actual = Helper.create_page_object(context, CheckoutInformationPage).get_error_message()
    assert actual == error, f"Checkout error is {actual!r}, expected {error!r}"
