import json
from pathlib import Path

from utilities.Exceptions.framework_exceptions import ConfigError

CONFIG_FILE = Path(__file__).resolve().parents[1] / "config" / "CONFIG.json"


class RunConfig:
    ############################################################################
    # Run settings
    ############################################################################
    def __init__(self, path: Path = CONFIG_FILE):
        """Read the settings of config/CONFIG.json: base_url, browser, headless, timeout, window_size."""
        with open(path, encoding="utf-8") as fh:
            self._settings = json.load(fh)

    def get(self, key: str, override: str | None = None) -> str:
        """The setting ``key``; ``override`` (from -D key=... or an environment variable) wins when given."""
        if override not in (None, ""):
            return override
        try:
            return str(self._settings[key])
        except KeyError:
            raise ConfigError(f"{CONFIG_FILE.name} has no setting {key!r}")
