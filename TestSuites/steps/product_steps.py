from behave import then, when

from utilities.Assertions.soft_assert import SoftAssert
from utilities.converters.money_converter import MoneyConverter
from utilities.enum.sort_option import SortOption
from utilities.TestDataUtil.test_data import TestData


@then('the product "{name}" should be listed with its description and price')
def verify_product_listed(context, name):
    product = TestData.get_product(context.products, name)
    text = context.shop.inventory.get_product_card_text(name)
    soft = SoftAssert()  # a wrong description and a wrong price are both reported
    soft.check_that(product["description"] in text, f"Card of {name!r} does not show its description: {text!r}")
    soft.check_that(product["price"] in text, f"Expected {product['price']} for {name}, card says: {text!r}")
    soft.assert_all()


@when('the customer sorts the products by "{option}"')
def sort_products(context, option):
    context.shop.inventory.sort_products(SortOption.from_label(option).value)  # a typo fails with the valid labels


@then("the products should be sorted by {sort_by} in {order} order")
def verify_products_sorted(context, sort_by, order):
    descending = order == "descending"
    if sort_by == "name":
        actual = context.shop.inventory.get_product_names()
        expected = sorted(context.products, reverse=descending)
    else:  # two products share a price, so the prices are compared, not the names
        actual = context.shop.inventory.get_product_prices()
        expected = sorted((MoneyConverter.to_float(p["price"]) for p in context.products.values()),
                          reverse=descending)
    assert actual == expected, f"Sorted by {sort_by} {order}: expected {expected}, found {actual}"


@then('the product page should show "{name}" with its description and price')
def verify_product_page(context, name):
    product = TestData.get_product(context.products, name)
    page = context.shop.product
    soft = SoftAssert()  # name, description and price: every wrong one in one failure
    soft.check_equal(page.get_product_name(), name, "Name")
    soft.check_equal(page.get_product_description(), product["description"], "Description")
    soft.check_equal(page.get_product_price(), product["price"], "Price")
    soft.assert_all()
