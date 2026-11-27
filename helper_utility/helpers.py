import re
import uuid

from faker import Faker
from selenium.webdriver.common.by import By


class Helper:
    _faker = Faker("en_US")  # Swag Labs is a US shop: US names and ZIP codes

    def __init__(self):
        strategies = {
            "id": By.ID,
            "name": By.NAME,
            "xpath": By.XPATH,
            "link": By.LINK_TEXT,
            "partial link": By.PARTIAL_LINK_TEXT,
            "css": By.CSS_SELECTOR,
            "tag_name": By.TAG_NAME,
            "class_name": By.CLASS_NAME,
            "default": By.XPATH,
        }
        self._strategies = strategies

    ############################################################################
    # Step helpers
    # Scope: tests/steps > test data, page objects
    ############################################################################
    @staticmethod
    def get_product_from_dataset(context, product_name):
        """Return the test data of one product from dataset/products.json: id, price, description.

        Fails the step with a clear message when the name is not in the file.
        """
        try:
            return context.products[product_name]
        except KeyError:
            raise AssertionError(f"Unknown product {product_name!r}: add it to dataset/products.json")

    @staticmethod
    def get_account(context, account_name):
        """Return the login (username, password) of one account named in a feature file.

        "standard-user", "locked-out-user", "problem-user" ... are the Swag Labs demo accounts from .env;
        the others are made up for every call (Faker), so no account is written in a file that goes to GitHub.
        """
        standard_user = context.accounts["standard-user"]
        made_up = {
            "unknown-user": {"username": f"{Helper._faker.user_name()}_{uuid.uuid4().hex[:4]}",
                             "password": Helper.random_password()},
            "wrong-password": {"username": standard_user["username"], "password": Helper.random_password()},
            "missing-username": {"username": "", "password": standard_user["password"]},
            "missing-password": {"username": standard_user["username"], "password": ""},
        }
        accounts = {**context.accounts, **made_up}
        try:
            return accounts[account_name]
        except KeyError:
            raise AssertionError(f"Unknown account {account_name!r}: use one of {sorted(accounts)}")

    @staticmethod
    def random_password() -> str:
        return Helper._faker.password(length=14, special_chars=True, digits=True, upper_case=True)

    @staticmethod
    def random_checkout_information() -> dict:
        """A made-up customer for the checkout form: first_name, last_name, postal_code."""
        return {
            "first_name": Helper._faker.first_name(),
            "last_name": Helper._faker.last_name(),
            "postal_code": Helper._faker.postcode(),
        }

    @staticmethod
    def split_names(names: str) -> list[str]:
        """'Sauce Labs Backpack, Sauce Labs Onesie' (a cell of an Examples table) -> a list of names."""
        return [name.strip() for name in names.split(",") if name.strip()]

    @staticmethod
    def create_page_object(context, page_class):
        """Create a page object (e.g. CartPage) bound to this scenario's browser, base URL and timeout."""
        return page_class(context.driver, context.base_url, context.timeout)

    ############################################################################
    # Element finder
    # Scope: BasePage > locator string -> (By, criteria)
    ############################################################################
    def by_locator(self, locator: str) -> tuple[str, str]:
        """
        :param locator: locator string
        :return: (strategy, criteria) to find element(s)
        """
        if not isinstance(locator, str) or not locator.strip():
            raise ValueError(f"A locator is a non-empty string, got {locator!r}")
        locator = locator.strip()
        prefix, criteria = "default", locator
        if not locator.startswith(("/", "(")):
            match = re.match(r"([A-Za-z_ ]+?)\s*[=:]\s*(.*)", locator, re.DOTALL)
            if match:
                prefix, criteria = match.group(1).strip().lower(), match.group(2)
        strategy = self._strategies.get(prefix)
        if strategy is None:
            raise ValueError(f"Element locator with prefix '{prefix}' is not supported: {locator!r}")
        return strategy, criteria
