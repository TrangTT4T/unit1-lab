from behave import given, then, when
from pages import CartPage, InventoryPage, ProductPage
from helper_utility.helpers import Helper


@given('the customer has "{names}" in the cart')
@when('the customer adds "{names}" to the cart')
def add_products_to_cart(context, names):
    inventory = Helper.create_page_object(context, InventoryPage)
    for name in Helper.split_names(names):
        Helper.get_product_from_dataset(context, name)
        inventory.add_product_to_cart(name)


@when("the customer adds the product to the cart")
def add_viewed_product_to_cart(context):
    Helper.create_page_object(context, ProductPage).add_to_cart()


@when('the customer removes "{name}" from the cart')
def remove_product_from_cart(context, name):
    cart = Helper.create_page_object(context, CartPage)
    cart.open_cart()
    cart.remove_product_from_cart(name)


@when('the customer removes "{name}" on the products page')
def remove_product_on_products_page(context, name):
    Helper.create_page_object(context, InventoryPage).remove_product_from_cart(name)


@when("the customer resets the app state")
def reset_app_state(context):
    Helper.create_page_object(context, InventoryPage).reset_app_state()


@then("the cart badge should show {count:d}")
def verify_cart_badge(context, count):
    Helper.create_page_object(context, InventoryPage).cart_badge_should_show(count)


@then('the button of "{name}" should say "{text}"')
def verify_cart_button_text(context, name, text):
    actual = Helper.create_page_object(context, InventoryPage).get_cart_button_text(name)
    assert actual == text, f"The button of {name!r} says {actual!r}, expected {text!r}"


@then('the cart should list "{names}"')
def verify_cart_lists(context, names):
    cart = Helper.create_page_object(context, CartPage)
    cart.open_cart()
    expected = sorted(Helper.split_names(names))
    actual = sorted(cart.get_product_names())
    assert actual == expected, f"The cart lists {actual}, expected {expected}"
