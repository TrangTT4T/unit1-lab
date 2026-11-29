import json
from pathlib import Path

from utilities.Exceptions.framework_exceptions import ConfigError

CONFIG_FILE = Path(__file__).resolve().parents[1] / "config" / "ENV_CONFIG.json"


class EnvConfig:
    ############################################################################
    # Environment settings
    ############################################################################
    def __init__(self, name: str | None = None):
        """Read one environment of config/ENV_CONFIG.json; ``name`` None = the file's "default"."""
        data = self.read_file()
        self.name = name or data["default"]
        if self.name not in data["environments"]:
            raise ConfigError(f"Unknown environment {self.name!r}: use one of {self.names()}")
        self._settings = data["environments"][self.name]

    @staticmethod
    def read_file() -> dict:
        with open(CONFIG_FILE, encoding="utf-8") as fh:
            return json.load(fh)

    @classmethod
    def names(cls) -> list[str]:
        """Every environment name in the file, e.g. ["local", "production"]."""
        return sorted(cls.read_file()["environments"])

    def get(self, key: str, override: str | None = None) -> str:
        """The setting ``key``; ``override`` (from -D key=... or an environment variable) wins when given."""
        if override not in (None, ""):
            return override
        try:
            return str(self._settings[key])
        except KeyError:
            raise ConfigError(f"Environment {self.name!r} has no setting {key!r} in {CONFIG_FILE.name}")
