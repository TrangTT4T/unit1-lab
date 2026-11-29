import json
import uuid
from pathlib import Path

from faker import Faker

from utilities.Exceptions.framework_exceptions import TestDataError

INPUTS = Path(__file__).resolve().parents[2] / "Inputs"


class TestData:
    __test__ = False  # not a test class, even though the name starts with "Test"
    _faker = Faker("en_US")  # Swag Labs is a US shop: US names and ZIP codes

    ############################################################################
    # Input file methods
    ############################################################################
    @staticmethod
    def read(file_name: str) -> dict:
        """The content of one JSON file in Inputs/, e.g. read("products.json")."""
        with open(INPUTS / file_name, encoding="utf-8") as fh:
            return json.load(fh)

    @classmethod
    def products(cls) -> dict:
        """Every product of Inputs/products.json by name: id, price, description."""
        return cls.read("products.json")["products"]

    @staticmethod
    def product(products: dict, name: str) -> dict:
        """The test data of the product ``name``; fails the step clearly when the name is not in the file."""
        try:
            return products[name]
        except KeyError:
            raise TestDataError(f"Unknown product {name!r}: add it to Inputs/products.json")

    @staticmethod
    def split_names(names: str) -> list[str]:
        """'Sauce Labs Backpack, Sauce Labs Onesie' (a cell of an Examples table) -> a list of names."""
        return [name.strip() for name in names.split(",") if name.strip()]

    ############################################################################
    # Made-up data methods (Faker: new values every run, nothing real in a file)
    ############################################################################
    @classmethod
    def random_password(cls) -> str:
        return cls._faker.password(length=14, special_chars=True, digits=True, upper_case=True)

    @classmethod
    def random_checkout_information(cls) -> dict:
        """A made-up customer for the checkout form: first_name, last_name, postal_code."""
        return {
            "first_name": cls._faker.first_name(),
            "last_name": cls._faker.last_name(),
            "postal_code": cls._faker.postcode(),
        }

    @classmethod
    def made_up_login(cls, name: str, standard_user: dict) -> dict | None:
        """A login that must be rejected, by its name in login.feature; None when ``name`` is a demo account.

        :param name: unknown-user, wrong-password, missing-username or missing-password
        :param standard_user: the standard demo account, for the logins that keep one half of it
        """
        username, password = standard_user["username"], standard_user["password"]
        if name == "unknown-user":
            return {"username": f"{cls._faker.user_name()}_{uuid.uuid4().hex[:4]}", "password": cls.random_password()}
        if name == "wrong-password":
            return {"username": username, "password": cls.random_password()}
        if name == "missing-username":
            return {"username": "", "password": password}
        if name == "missing-password":
            return {"username": username, "password": ""}
        return None
