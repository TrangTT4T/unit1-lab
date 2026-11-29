from enum import Enum

from utilities.Exceptions.framework_exceptions import TestDataError


class SortOption(Enum):
    """The options of the sort list on the products page, by their visible text."""
    NAME_A_TO_Z = "Name (A to Z)"
    NAME_Z_TO_A = "Name (Z to A)"
    PRICE_LOW_TO_HIGH = "Price (low to high)"
    PRICE_HIGH_TO_LOW = "Price (high to low)"

    @classmethod
    def from_label(cls, label: str) -> "SortOption":
        """The option with the visible text ``label``; a typo in a feature file fails with the valid labels."""
        for option in cls:
            if option.value == label:
                return option
        raise TestDataError(f"Unknown sort option {label!r}: use one of {[o.value for o in cls]}")

    @property
    def sorts_by_price(self) -> bool:
        return self.name.startswith("PRICE")

    @property
    def descending(self) -> bool:
        return self in (SortOption.NAME_Z_TO_A, SortOption.PRICE_HIGH_TO_LOW)
