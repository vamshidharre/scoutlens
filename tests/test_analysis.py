import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scoutlens.analysis import cluster_patterns, flag_anomalies, operator_profile
from scoutlens.report import coach_report
from scoutlens.sample_data import generate_sample_rounds


def test_sample_data_is_deterministic():
    assert generate_sample_rounds() == generate_sample_rounds()


def test_planted_ascent_pattern_is_found():
    patterns = cluster_patterns(generate_sample_rounds())
    assert any(p.key.startswith("Ascent|attack|A|smoke") for p in patterns)


def test_anomalies_flag_late_contact():
    anomalies = flag_anomalies(generate_sample_rounds())
    assert anomalies
    assert all(a.score >= 2.0 for a in anomalies)


def test_operator_profile_covers_maps():
    profile = operator_profile(generate_sample_rounds())
    assert set(profile) == {"Ascent", "Lotus", "Haven"}


def test_report_contains_evidence_links():
    report = coach_report(generate_sample_rounds())
    assert "Evidence:" in report
    assert "sample-match-" in report


def test_patterns_do_not_merge_teams():
    from scoutlens.models import Round
    rounds = [
        Round("m1", i, "Ascent", team, "attack", "A", 30.0, ("smoke",), 0, True)
        for i, team in enumerate(["Alpha", "Alpha", "Beta"], start=1)
    ]
    assert cluster_patterns(rounds) == []
