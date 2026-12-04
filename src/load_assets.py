from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Asset:
    symbol: str
    name: str
    currency: str


def load_assets(config_path: str | Path) -> list[Asset]:
    path = Path(config_path)

    if not path.is_file():
        raise FileNotFoundError(f"Asset configuration not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        document = yaml.safe_load(file)

    if not isinstance(document, dict) or not isinstance(document.get("assets"), list):
        raise ValueError("The asset configuration must contain an 'assets' list")

    entries = document["assets"]
    if not entries:
        raise ValueError("The asset configuration cannot be empty")

    assets: list[Asset] = []
    symbols: set[str] = set()

    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Asset #{index} must be a mapping")

        missing = {"symbol", "name", "currency"} - entry.keys()
        if missing:
            fields = ", ".join(sorted(missing))
            raise ValueError(f"Asset #{index} is missing required fields: {fields}")

        symbol = str(entry["symbol"]).strip().upper()
        name = str(entry["name"]).strip()
        currency = str(entry["currency"]).strip().upper()

        if not symbol or not name or not currency:
            raise ValueError(f"Asset #{index} contains an empty required field")
        if symbol in symbols:
            raise ValueError(f"Duplicate asset symbol: {symbol}")

        symbols.add(symbol)
        assets.append(Asset(symbol=symbol, name=name, currency=currency))

    return assets
