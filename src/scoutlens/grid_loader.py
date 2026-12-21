from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

from .models import Round
from .utility_map import UtilityEvent

"""Loader for official GRID VALORANT event files (events_<seriesId>_grid.jsonl[.zst]).

Data licence: GRID hackathon data is for this hackathon only — do not commit
data files to a public repository. This loader reads local copies at runtime.
"""


def _iter_lines(path: Path):
    if path.suffix == ".zst":
        proc = subprocess.run(
            ["zstd", "-dc", str(path)], capture_output=True, text=True, check=True
        )
        yield from proc.stdout.splitlines()
    else:
        yield from path.read_text(encoding="utf-8").splitlines()


def _parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_grid_series(path: str | Path, scout_team_id: str | None = None):
    """Return (rounds, utility_events) for one GRID series file.

    Rounds are recorded from the scouted team's perspective (default: the
    first team seen). Utility events carry normalised map coordinates
    using the map bounds GRID provides.
    """
    path = Path(path)
    teams: dict[str, str] = {}
    map_name = "Unknown"
    bounds = None
    round_number = 0
    round_started_at: datetime | None = None
    current: dict | None = None
    rounds: list[Round] = []
    utility_events: list[UtilityEvent] = []

    def finish(winner_id: str | None):
        nonlocal current
        if current is None:
            return
        team_id = scout_team_id or current["team_ids"][0]
        side = current["sides"].get(team_id, "attacker")
        rounds.append(
            Round(
                match_id=current["series_id"],
                round_number=current["round_number"],
                map_name=current["map_name"],
                team=teams.get(team_id, team_id),
                side="attack" if side == "attacker" else "defence",
                site=current["site"],
                first_contact_s=current["first_contact_s"],
                utility_used=tuple(current["utility"].get(team_id, ())),
                operator_kills=current["operator_kills"].get(team_id, 0),
                won=(winner_id == team_id),
            )
        )
        current = None

    for line in _iter_lines(path):
        if not line.strip():
            continue
        envelope = json.loads(line)
        occurred = envelope.get("occurredAt")
        for event in envelope.get("events", []):
            etype = event.get("type")
            actor = event.get("actor", {})
            state = actor.get("state", {})

            if etype == "series-started-game":
                for team in state.get("teams", []):
                    teams[str(team["id"])] = team.get("name", str(team["id"]))

            elif etype == "game-started-round":
                finish(None)
                round_number += 1
                game_state = state
                if game_state.get("map"):
                    map_name = game_state["map"].get("name", map_name).title()
                    bounds = game_state["map"].get("bounds")
                sides = {}
                team_ids = []
                for team in game_state.get("teams", []):
                    tid = str(team["id"])
                    team_ids.append(tid)
                    teams.setdefault(tid, team.get("name", tid))
                    if team.get("side"):
                        sides[tid] = team["side"]
                round_started_at = _parse_time(occurred) if occurred else None
                current = {
                    "series_id": str(envelope.get("seriesId", path.stem)),
                    "round_number": round_number,
                    "map_name": map_name,
                    "team_ids": team_ids,
                    "sides": sides,
                    "site": "mid",
                    "first_contact_s": None,
                    "utility": {},
                    "operator_kills": {},
                }

            elif current is not None and etype == "round-ended-freezetime":
                # First-contact timing is measured from freezetime end.
                if occurred:
                    round_started_at = _parse_time(occurred)

            elif current is not None and etype == "player-used-ability":
                team_id = str(state.get("teamId", ""))
                ability = event.get("target", {}).get("id", "ability")
                current["utility"].setdefault(team_id, []).append(ability)
                position = state.get("game", {}).get("position")
                if position and bounds:
                    span_x = bounds["max"]["x"] - bounds["min"]["x"] or 1
                    span_y = bounds["max"]["y"] - bounds["min"]["y"] or 1
                    utility_events.append(
                        UtilityEvent(
                            map_name=map_name,
                            utility=ability,
                            x=min(1.0, max(0.0, (position["x"] - bounds["min"]["x"]) / span_x)),
                            y=min(1.0, max(0.0, (position["y"] - bounds["min"]["y"]) / span_y)),
                            round_id=f"{current['series_id']}#r{current['round_number']}",
                        )
                    )

            elif current is not None and etype == "player-killed-player":
                if current["first_contact_s"] is None and occurred and round_started_at:
                    current["first_contact_s"] = max(
                        0.0, (_parse_time(occurred) - round_started_at).total_seconds()
                    )
                team_id = str(state.get("teamId", ""))
                weapon_kills = (
                    actor.get("stateDelta", {}).get("round", {}).get("weaponKills", {})
                )
                if any("operator" in w.lower() for w in weapon_kills):
                    current["operator_kills"][team_id] = (
                        current["operator_kills"].get(team_id, 0) + 1
                    )

            elif current is not None and etype == "player-completed-plantBomb":
                # Plant position side of map is a rough site proxy until
                # site labels are joined from the ability supplements.
                current["site"] = "plant"

            elif etype == "team-won-round":
                finish(str(actor.get("id")))

    finish(None)
    return rounds, utility_events
