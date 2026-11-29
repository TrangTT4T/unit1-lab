class FrameworkError(Exception):
    """A problem of the test set-up, not of the shop under test."""


class ConfigError(FrameworkError):
    """config/ENV_CONFIG.json or a -D option is wrong."""


class TestDataError(FrameworkError):
    """A feature file names data that is not in Inputs/ or .env."""
    __test__ = False  # not a test class, even though the name starts with "Test"


class LoginStateError(FrameworkError):
    """The saved login (cookie) no longer opens the products page."""
