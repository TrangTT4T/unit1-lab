import os
from pathlib import Path

from dotenv import load_dotenv

from utilities.enum.account import Account
from utilities.Exceptions.framework_exceptions import TestDataError

PASSWORD_VARIABLE = "SWAG_PASSWORD"


class CredentialsManager:
    ############################################################################
    # Account methods
    ############################################################################
    def __init__(self, env_file: Path):
        """Read the demo accounts from ``env_file`` (.env, which git ignores): never from a file that is pushed."""
        load_dotenv(env_file)
        self.password = os.getenv(PASSWORD_VARIABLE, "")

    def account(self, name: str) -> dict:
        """{"username": ..., "password": ...} of the demo account ``name``, e.g. "problem-user"."""
        try:
            account = Account(name)
        except ValueError:
            raise TestDataError(f"Unknown account {name!r}: use one of {Account.names()}")
        return {"username": os.getenv(account.username_variable, ""), "password": self.password}

    def missing_variables(self, names: list[str]) -> list[str]:
        """The .env variables still empty for the accounts ``names`` (and the password)."""
        missing = [Account(name).username_variable for name in sorted(set(names))
                   if not os.getenv(Account(name).username_variable)]
        return missing + ([] if self.password else [PASSWORD_VARIABLE])
