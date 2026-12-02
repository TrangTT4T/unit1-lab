class SoftAssert:
    ############################################################################
    # Soft assert methods
    # Collect every wrong value of one step, then fail once with all of them
    ############################################################################
    def __init__(self):
        self.failures: list[str] = []

    def check_that(self, condition: bool, message: str):
        """Note ``message`` when ``condition`` is false; the step goes on."""
        if not condition:
            self.failures.append(message)

    def check_equal(self, actual, expected, label: str):
        """Note a failure when ``actual`` differs from ``expected``."""
        self.check_that(actual == expected, f"{label}: found {actual!r}, expected {expected!r}")

    def assert_all(self):
        """Fail with every noted failure, one per line."""
        if self.failures:
            raise AssertionError(f"{len(self.failures)} check(s) failed:\n  - " + "\n  - ".join(self.failures))
