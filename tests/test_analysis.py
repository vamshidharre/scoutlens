import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scoutlens.analysis import cluster_patterns, flag_anomalies, operator_profile
from scoutlens.models import Round
from scoutlens.report import coach_report
from scoutlens.sample_data import generate_sample_rounds


def test_sample_data_is_deterministic():
    assert generate_sample_rounds() == generate_sample_rounds()


def test_planted_ascent_pattern_is_found():
    patterns = cluster_patterns(generate_sample_rounds())
    assert any(p.key.startswith("Ascent|attack|A|smoke") for p in patterns)


def test_matching_openings_from_different_teams_do_not_form_a_pattern():
    rounds = [
        Round("match", i, "Ascent", team, "attack", "A", 10.0, ("smoke",))
        for i, team in enumerate(("Alpha", "Alpha", "Beta"), 1)
    ]
    assert cluster_patterns(rounds) == []
    pattern, = cluster_patterns(rounds, min_rounds=2)
    assert pattern.key == "Ascent|attack|A|smoke|Alpha"
    assert pattern.rounds == rounds[:2]


def test_anomalies_use_each_teams_timed_rounds_and_sort_by_score():
    rounds = [
        Round("match", i, "Ascent", team, "attack", "A", timing)
        for i, (team, timing) in enumerate(
            [("Alpha", t) for t in (0, 10, 10, 10, 10)]
            + [("Beta", t) for t in (60, 60, 60, 60, 60, 90)]
            + [("Gamma", t) for t in (10, 10, 10, 90, None)], 1
        )
    ]
    anomalies = flag_anomalies(rounds, z_threshold=1.5)
    assert [a.round_ for a in anomalies] == [rounds[10], rounds[0]]
    assert anomalies[1].score == 2.0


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
