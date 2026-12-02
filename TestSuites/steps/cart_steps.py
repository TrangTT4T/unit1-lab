from behave import given, then, when

from utilities.TestDataUtil.test_data import TestData


@given('the customer has "{names}" in the cart')
@when('the customer adds "{names}" to the cart')
def add_products_to_cart(context, names):
    for name in TestData.split_product_names(names):
        TestData.get_product(context.products, name)
        context.shop.inventory.add_product_to_cart(name)


@when("the customer adds the product to the cart")
def add_viewed_product_to_cart(context):
    context.shop.product.add_to_cart()


@when('the customer removes "{name}" from the cart')
def remove_product_from_cart(context, name):
    context.shop.header.open_cart()
    context.shop.cart.remove_product_from_cart(name)


@when('the customer removes "{name}" on the products page')
def remove_product_on_products_page(context, name):
    context.shop.inventory.remove_product_from_cart(name)


@when("the customer resets the app state")
def reset_app_state(context):
    context.shop.menu.reset_app_state()


@then("the cart badge should show {count:d}")
def verify_cart_badge(context, count):
    context.shop.header.wait_until_cart_badge_shows(count)


@then('the button of "{name}" should say "{text}"')
def verify_cart_button_text(context, name, text):
    actual = context.shop.inventory.get_cart_button_text(name)
    assert actual == text, f"The button of {name!r} says {actual!r}, expected {text!r}"


@then('the cart should list "{names}"')
def verify_cart_lists(context, names):
    context.shop.header.open_cart()
    expected = sorted(TestData.split_product_names(names))
    actual = sorted(context.shop.cart.get_product_names())
    assert actual == expected, f"The cart lists {actual}, expected {expected}"
