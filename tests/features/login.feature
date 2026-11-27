@login
Feature: Customer login
  As a customer
  I want only valid accounts to log me in
  So that my account stays safe

  Background:
    Given the customer is on the login page

  @high @smoke @secure_login
  Scenario: Customer logs in and sees the products
    When the customer logs in with the account of this run
    Then the products page should be shown

  @high @negative @regression @secure_login
  Scenario Outline: Login is rejected
    When the customer logs in as "<account>"
    Then the login error should be "<error>"

    Examples:
      | account          | error                                                                     |
      | unknown-user     | Epic sadface: Username and password do not match any user in this service |
      | wrong-password   | Epic sadface: Username and password do not match any user in this service |
      | locked-out-user  | Epic sadface: Sorry, this user has been locked out.                       |
      | missing-username | Epic sadface: Username is required                                        |
      | missing-password | Epic sadface: Password is required                                        |

  @high @regression @secure_login
  Scenario: Customer logs out
    Given the customer is logged in
    When the customer logs out
    Then the login form should be shown
