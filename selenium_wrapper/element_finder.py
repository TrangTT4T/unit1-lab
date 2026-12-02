import re

from selenium.webdriver.common.by import By


class ElementFinder:
    ############################################################################
    # Element finder
    ############################################################################
    STRATEGIES = {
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

    def to_selenium_locator(self, locator: str) -> tuple[str, str]:
        """Turn a locator string into what Selenium's find methods take.

        "//button" and "(//a)[1]" are XPath; "css=.title", "id: login-button" use the named strategy.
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
        strategy = self.STRATEGIES.get(prefix)
        if strategy is None:
            raise ValueError(f"Element locator with prefix '{prefix}' is not supported: {locator!r}")
        return strategy, criteria
