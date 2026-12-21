import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scoutlens.dashboard import render_dashboard
from scoutlens.loader import load_rounds
from scoutlens.sample_data import generate_sample_rounds


def test_load_json_rounds():
    rows = [
        {
            "matchId": "m1",
            "round": 3,
            "map": "Ascent",
            "team_name": "Opponent",
            "side": "attack",
            "site": "A",
            "firstContactSeconds": 31.5,
            "utility": "smoke, flash",
            "operatorKills": 1,
            "won": "true",
        }
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "rounds.json"
        path.write_text(json.dumps(rows), encoding="utf-8")
        rounds = load_rounds(path)
    assert len(rounds) == 1
    assert rounds[0].evidence_id == "m1#r3"
    assert rounds[0].utility_used == ("smoke", "flash")
    assert rounds[0].won is True


def test_dashboard_renders_patterns_and_evidence():
    html = render_dashboard(generate_sample_rounds())
    assert "ScoutLens" in html
    assert "sample-match-" in html
