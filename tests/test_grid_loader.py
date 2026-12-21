import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scoutlens.grid_loader import load_grid_series


def _envelope(occurred, events):
    return {"seriesId": "99", "occurredAt": occurred, "events": events}


def test_grid_loader_distinguishes_missing_contact_from_zero(tmp_path):
    start = {"type": "game-started-round", "actor": {"state": {"teams": [{"id": "1"}]}}}
    kill = {"type": "player-killed-player"}
    lines = [
        _envelope("2025-01-01T00:00:00Z", [start]),
        _envelope(None, [kill]),
        _envelope("2025-01-01T00:01:00Z", [start, kill]),
        _envelope("2025-01-01T00:01:10Z", [kill]),
    ]
    path = tmp_path / "events_99_grid.jsonl"
    path.write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
    rounds, _ = load_grid_series(path)
    assert [r.first_contact_s for r in rounds] == [None, 0.0]


def test_grid_loader_parses_rounds_and_utility():
    lines = [
        _envelope("2025-01-01T00:00:00Z", [{
            "type": "series-started-game",
            "actor": {"id": "99", "state": {"teams": [
                {"id": "1", "name": "Alpha"}, {"id": "2", "name": "Beta"}]}},
        }]),
        _envelope("2025-01-01T00:00:01Z", [{
            "type": "game-started-round",
            "actor": {"id": "g1", "state": {
                "map": {"name": "ascent", "bounds": {"min": {"x": 0, "y": 0}, "max": {"x": 100, "y": 100}}},
                "teams": [{"id": "1", "name": "Alpha", "side": "attacker"},
                          {"id": "2", "name": "Beta", "side": "defender"}]}},
        }]),
        _envelope("2025-01-01T00:00:30Z", [{"type": "round-ended-freezetime", "actor": {}}]),
        _envelope("2025-01-01T00:00:35Z", [{
            "type": "player-used-ability",
            "actor": {"id": "p1", "state": {"teamId": "1", "game": {"position": {"x": 80, "y": 20}}}},
            "target": {"id": "smoke"},
        }]),
        _envelope("2025-01-01T00:00:42Z", [{
            "type": "player-killed-player",
            "actor": {"id": "p1", "state": {"teamId": "1"},
                      "stateDelta": {"round": {"weaponKills": {"operator": 1}}}},
        }]),
        _envelope("2025-01-01T00:01:40Z", [{
            "type": "team-won-round", "actor": {"id": "1", "state": {}},
        }]),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "events_99_grid.jsonl"
        path.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
        rounds, events = load_grid_series(path)
    assert len(rounds) == 1
    assert rounds[0].team == "Alpha" and rounds[0].won is True
    assert rounds[0].first_contact_s == 12.0
    assert rounds[0].operator_kills == 1
    assert events[0].utility == "smoke" and events[0].x == 0.8
