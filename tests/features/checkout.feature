@checkout
Feature: Checkout
  As a customer
  I want to pay for the products in my cart
  So that I receive my order

  Background:
    Given the customer is logged in

  @critical @smoke @checkout
  Scenario: Customer completes an order
    Given the customer has "Sauce Labs Backpack" in the cart
    When the customer checks out as a new customer
    And the customer finishes the order
    Then the confirmation "Thank you for your order!" should be shown
    And the cart badge should show 0

  @critical @regression @checkout
  Scenario Outline: Checkout overview shows the item total, tax and total
    Given the customer has "<products>" in the cart
    When the customer checks out as a new customer
    Then the item total should be "<item_total>"
    And the tax should be "<tax>"
    And the total should be "<total>"

    Examples:
      | products                                   | item_total | tax    | total  |
      | Sauce Labs Backpack                        | $29.99     | $2.40  | $32.39 |
      | Sauce Labs Backpack, Sauce Labs Bike Light | $39.98     | $3.20  | $43.18 |

  @critical @negative @regression @checkout
  Scenario Outline: Checkout information is required
    Given the customer has "Sauce Labs Onesie" in the cart
    When the customer checks out without a <field>
    Then the checkout error should be "<error>"

    Examples:
      | field       | error                          |
      | first name  | Error: First Name is required  |
      | last name   | Error: Last Name is required   |
      | postal code | Error: Postal Code is required |

  @critical @regression @checkout
  Scenario Outline: The PDF receipt matches the order
    Given the customer has "<products>" in the cart
    When the customer checks out as a new customer
    And the customer finishes the order
    And the customer downloads the PDF receipt
    Then the PDF receipt should be a one-page "Order Receipt" named like "^swag-labs-order-[0-9_-]+\.pdf$"
    And the PDF receipt should be dated today and ship to the customer
    And the PDF receipt should list "<products>" at their prices
    And the PDF receipt totals should be "<item_total>", "<tax>" and "<total>"

    Examples:
      | products                                   | item_total | tax   | total  |
      | Sauce Labs Backpack                        | $29.99     | $2.40 | $32.39 |
      | Sauce Labs Backpack, Sauce Labs Bike Light | $39.98     | $3.20 | $43.18 |
