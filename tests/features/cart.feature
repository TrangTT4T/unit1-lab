@cart
Feature: Shopping cart
  As a customer
  I want to manage products in my cart
  So that I can buy what I need

  Background:
    Given the customer is logged in

  @critical @smoke @add_to_cart
  Scenario: Add one product to the cart
    When the customer adds "Sauce Labs Backpack" to the cart
    Then the cart badge should show 1
    And the button of "Sauce Labs Backpack" should say "Remove"
    And the cart should list "Sauce Labs Backpack"

  @critical @regression @add_to_cart
  Scenario Outline: Add several products to the cart
    When the customer adds "<products>" to the cart
    Then the cart badge should show <count>
    And the cart should list "<products>"

    Examples:
      | products                                                                            | count |
      | Sauce Labs Backpack, Sauce Labs Bike Light                                          | 2     |
      | Sauce Labs Bolt T-Shirt, Sauce Labs Fleece Jacket, Test.allTheThings() T-Shirt (Red) | 3     |

  @critical @regression @add_to_cart
  Scenario: Add a product from its product page
    When the customer opens the product page of "Sauce Labs Bike Light"
    And the customer adds the product to the cart
    Then the cart badge should show 1

  @critical @regression @update_cart
  Scenario: Remove a product from the cart
    Given the customer has "Sauce Labs Backpack, Sauce Labs Onesie" in the cart
    When the customer removes "Sauce Labs Backpack" from the cart
    Then the cart should list "Sauce Labs Onesie"
    And the cart badge should show 1

  @critical @regression @update_cart
  Scenario: Remove a product from the products page
    Given the customer has "Sauce Labs Onesie" in the cart
    When the customer removes "Sauce Labs Onesie" on the products page
    Then the cart badge should show 0
    And the button of "Sauce Labs Onesie" should say "Add to cart"

  # Finding F1 (checked 2026-11-27): after Reset App State the cart is empty but the button still
  # says "Remove". Excluded by default (behave.ini); run it with: behave --tags=@known_defect
  @critical @regression @update_cart @known_defect
  Scenario: Reset App State empties the cart and resets the buttons
    Given the customer has "Sauce Labs Backpack" in the cart
    When the customer resets the app state
    Then the cart badge should show 0
    And the button of "Sauce Labs Backpack" should say "Add to cart"
