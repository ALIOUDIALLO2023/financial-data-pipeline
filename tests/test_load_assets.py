from pathlib import Path

import pytest

from src.config import ASSETS_FILE
from src.load_assets import load_assets


def test_load_assets_from_project_configuration():
    assets = load_assets(ASSETS_FILE)

    assert len(assets) == 10
    assert assets[0].symbol == "XIU.TO"
    assert assets[0].currency == "CAD"


def test_load_assets_rejects_missing_file(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_assets(tmp_path / "missing.yml")


def test_load_assets_rejects_empty_configuration(tmp_path: Path):
    config = tmp_path / "assets.yml"
    config.write_text("assets: []\n", encoding="utf-8")

    with pytest.raises(ValueError, match="cannot be empty"):
        load_assets(config)


def test_load_assets_rejects_missing_required_field(tmp_path: Path):
    config = tmp_path / "assets.yml"
    config.write_text(
        "assets:\n  - symbol: RY.TO\n    currency: CAD\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="missing required fields: name"):
        load_assets(config)


def test_load_assets_rejects_duplicate_symbol(tmp_path: Path):
    config = tmp_path / "assets.yml"
    config.write_text(
        "assets:\n"
        "  - symbol: RY.TO\n    name: Royal Bank\n    currency: CAD\n"
        "  - symbol: ry.to\n    name: Royal duplicate\n    currency: CAD\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Duplicate asset symbol: RY.TO"):
        load_assets(config)
