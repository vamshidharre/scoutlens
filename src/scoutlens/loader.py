from __future__ import annotations

import csv
import json
from pathlib import Path

from .models import Round

# Column aliases seen in GRID-style exports and common spreadsheets.
_ALIASES = {
    "match_id": ("match_id", "matchId", "series_id", "game_id"),
    "round_number": ("round_number", "roundNumber", "round"),
    "map_name": ("map_name", "map", "mapName"),
    "team": ("team", "team_name", "teamName"),
    "side": ("side",),
    "site": ("site", "plant_site", "hit_site"),
    "first_contact_s": ("first_contact_s", "firstContactSeconds", "first_contact"),
    "utility_used": ("utility_used", "utility", "abilities_used"),
    "operator_kills": ("operator_kills", "operatorKills"),
    "won": ("won", "round_won", "win"),
}


def _pick(row: dict, field: str, default=None):
    for alias in _ALIASES[field]:
        if alias in row and row[alias] not in (None, ""):
            return row[alias]
    return default


def _to_round(row: dict) -> Round:
    utility = _pick(row, "utility_used", ())
    if isinstance(utility, str):
        utility = tuple(u.strip() for u in utility.replace(";", ",").split(",") if u.strip())
    won = _pick(row, "won", False)
    if isinstance(won, str):
        won = won.strip().lower() in {"true", "1", "yes", "won"}
    contact = _pick(row, "first_contact_s")
    return Round(
        match_id=str(_pick(row, "match_id", "match")),
        round_number=int(_pick(row, "round_number", 0)),
        map_name=str(_pick(row, "map_name", "Unknown")),
        team=str(_pick(row, "team", "Opponent")),
        side=str(_pick(row, "side", "attack")).lower(),
        site=str(_pick(row, "site", "A")),
        first_contact_s=float(contact) if contact is not None else None,
        utility_used=tuple(utility),
        operator_kills=int(_pick(row, "operator_kills", 0)),
        won=bool(won),
    )


def load_rounds(path: str | Path) -> list[Round]:
    """Load rounds from a GRID-style CSV or JSON export."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        rows = data["rounds"] if isinstance(data, dict) else data
        return [_to_round(row) for row in rows]
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as fh:
            return [_to_round(row) for row in csv.DictReader(fh)]
    raise ValueError(f"Unsupported file type: {path.suffix} (use .csv or .json)")
