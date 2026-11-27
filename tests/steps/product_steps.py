from behave import then, when
from pages import BasePage, InventoryPage, ProductPage
from helper_utility.helpers import Helper


@then('the product "{name}" should be listed with its description and price')
def verify_product_listed(context, name):
    product = Helper.get_product_from_dataset(context, name)
    text = Helper.create_page_object(context, InventoryPage).get_product_card_text(name)
    assert product["description"] in text, f"Card of {name!r} does not show its description: {text!r}"
    assert product["price"] in text, f"Expected {product['price']} for {name}, card says: {text!r}"


@when('the customer sorts the products by "{option}"')
def sort_products(context, option):
    Helper.create_page_object(context, InventoryPage).sort_products(option)


@then("the products should be sorted by {sort_by} in {order} order")
def verify_products_sorted(context, sort_by, order):
    inventory = Helper.create_page_object(context, InventoryPage)
    descending = order == "descending"
    if sort_by == "name":
        actual = inventory.get_product_names()
        expected = sorted(context.products, reverse=descending)
    else:  # two products share a price, so the prices are compared, not the names
        actual = inventory.get_product_prices()
        expected = sorted((BasePage.money_to_float(p["price"]) for p in context.products.values()), reverse=descending)
    assert actual == expected, f"Sorted by {sort_by} {order}: expected {expected}, found {actual}"


@then('the product page should show "{name}" with its description and price')
def verify_product_page(context, name):
    product = Helper.get_product_from_dataset(context, name)
    product_page = Helper.create_page_object(context, ProductPage)
    assert product_page.get_product_name() == name, f"Name is {product_page.get_product_name()!r}"
    assert product_page.get_product_description() == product["description"], "Wrong description"
    assert product_page.get_product_price() == product["price"], (
        f"Price is {product_page.get_product_price()!r}, expected {product['price']!r}")
