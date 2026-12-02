from enum import Enum


class Account(Enum):
    """The Swag Labs demo accounts, by the name the feature files use, and the .env variable of each username."""
    STANDARD = "standard-user"
    LOCKED_OUT = "locked-out-user"
    PROBLEM = "problem-user"
    PERFORMANCE_GLITCH = "performance-glitch-user"
    ERROR = "error-user"
    VISUAL = "visual-user"

    @property
    def username_variable(self) -> str:
        """e.g. "SWAG_PROBLEM_USERNAME"; the standard user is plain "SWAG_USERNAME"."""
        return "SWAG_USERNAME" if self is Account.STANDARD else f"SWAG_{self.name}_USERNAME"

    @classmethod
    def all_names(cls) -> list[str]:
        return [account.value for account in cls]
