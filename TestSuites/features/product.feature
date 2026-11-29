@product
Feature: Product information
  As a customer
  I want correct product names, descriptions and prices, in the order I choose
  So that I know what I am buying

  Background:
    Given the customer is logged in

  @high @regression @browse_catalog
  Scenario Outline: Products page shows the product at its price
    Then the product "<product>" should be listed with its description and price

    Examples:
      | product                           |
      | Sauce Labs Backpack               |
      | Sauce Labs Bike Light             |
      | Sauce Labs Bolt T-Shirt           |
      | Sauce Labs Fleece Jacket          |
      | Sauce Labs Onesie                 |
      | Test.allTheThings() T-Shirt (Red) |

  @medium @regression @browse_catalog
  Scenario Outline: Sort the products
    When the customer sorts the products by "<option>"
    Then the products should be sorted by <sort_by> in <order> order

    Examples:
      | option              | sort_by | order      |
      | Name (A to Z)       | name    | ascending  |
      | Name (Z to A)       | name    | descending |
      | Price (low to high) | price   | ascending  |
      | Price (high to low) | price   | descending |

  @high @regression @product_details
  Scenario: Product page shows the same name, description and price
    When the customer opens the product page of "Sauce Labs Fleece Jacket"
    Then the product page should show "Sauce Labs Fleece Jacket" with its description and price
