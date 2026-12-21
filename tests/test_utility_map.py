import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scoutlens.sample_data import generate_utility_events
from scoutlens.utility_map import heatmap_grid, hottest_zones, render_heatmap_svg


def test_utility_events_deterministic_and_in_bounds():
    events = generate_utility_events()
    assert events == generate_utility_events()
    assert all(0.0 <= e.x <= 1.0 and 0.0 <= e.y <= 1.0 for e in events)


def test_heatmap_counts_match_events():
    events = generate_utility_events()
    grid = heatmap_grid(events, "Ascent")
    assert sum(sum(row) for row in grid) == sum(1 for e in events if e.map_name == "Ascent")


def test_hottest_zone_and_svg():
    events = generate_utility_events()
    assert hottest_zones(events, "Ascent")
    svg = render_heatmap_svg(events, "Ascent")
    assert "<svg" in svg and "Ascent" in svg
