from pathlib import Path


def write_environment_properties(results_folder: Path, settings: dict):
    """Write environment.properties into the Allure results: the "Environment" box of the report."""
    results_folder.mkdir(parents=True, exist_ok=True)
    lines = [f"{key}={value}" for key, value in settings.items()]
    (results_folder / "environment.properties").write_text("\n".join(lines) + "\n", encoding="utf-8")
