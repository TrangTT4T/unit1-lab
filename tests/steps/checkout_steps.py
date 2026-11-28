import re
from datetime import datetime

from behave import then, when
from pages import CartPage, CheckoutCompletePage, CheckoutInformationPage, CheckoutOverviewPage
from helper_utility.helpers import Helper
from helper_utility.pdf_receipt import PdfReceipt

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
    context.customer = Helper.random_checkout_information()  # made up for every run; the PDF steps check it
    start_checkout(context, context.customer)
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


@when("the customer downloads the PDF receipt")
def download_pdf_receipt(context):
    pdf_path = Helper.create_page_object(context, CheckoutCompletePage).download_pdf_order(context.download_dir)
    context.receipt = PdfReceipt(pdf_path)


@then('the PDF receipt should be a one-page "{title}" named like "{file_name_pattern}"')
def verify_pdf_file(context, title, file_name_pattern):
    receipt = context.receipt
    assert re.match(file_name_pattern, receipt.path.name), f"Unexpected file name {receipt.path.name}"
    assert receipt.page_count == 1, f"The PDF has {receipt.page_count} pages"
    assert receipt.contains(title), f"{title!r} is not in the PDF"


@then("the PDF receipt should be dated today and ship to the customer")
def verify_pdf_date_and_customer(context):
    receipt, customer, today = context.receipt, context.customer, datetime.now()
    assert receipt.order_date.startswith(f"{today:%B} {today.day}, {today.year}"), f"Order date {receipt.order_date!r}"
    expected_name = f"{customer['first_name']} {customer['last_name']}"
    assert receipt.customer_name == expected_name, f"Ships to {receipt.customer_name!r}, expected {expected_name!r}"
    assert receipt.postal_code == customer["postal_code"], f"Postal code {receipt.postal_code!r}"


@then('the PDF receipt should list "{names}" at their prices')
def verify_pdf_items(context, names):
    names = Helper.split_names(names)
    expected = {name: Helper.get_product_from_dataset(context, name)["price"] for name in names}
    receipt = context.receipt
    assert receipt.item_count == len(expected), f"The PDF lists {receipt.items}, expected {expected}"
    actual = receipt.item_prices(names)
    assert actual == expected, f"The PDF shows {actual}, expected {expected}"


@then('the PDF receipt totals should be "{item_total}", "{tax}" and "{total}"')
def verify_pdf_totals(context, item_total, tax, total):
    expected = {"item_total": item_total, "tax": tax, "total": total}
    assert context.receipt.totals == expected, f"The PDF totals are {context.receipt.totals}, expected {expected}"
