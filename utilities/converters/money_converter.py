import re


class MoneyConverter:
    ############################################################################
    # Money methods
    ############################################################################
    MONEY_PATTERN = re.compile(r"\$\s?([\d,]+\.\d{2})")

    @classmethod
    def to_float(cls, text: str) -> float:
        """
        :param text: text with a $ amount in it, e.g. "Item total: $29.99"
        :return: the amount as a float
        """
        match = cls.MONEY_PATTERN.search(text)
        if not match:
            raise ValueError(f"No $ amount found in: {text!r}")
        return float(match.group(1).replace(",", ""))
