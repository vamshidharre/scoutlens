from __future__ import annotations

import statistics
from collections import Counter, defaultdict

from .models import Anomaly, Pattern, Round


def cluster_patterns(rounds: list[Round], min_rounds: int = 3) -> list[Pattern]:
    """Group rounds into recurring patterns by (map, side, site, opening utility)."""
    groups: dict[tuple[str, str, str, str, str], list[Round]] = defaultdict(list)
    for r in rounds:
        opening = r.utility_used[0] if r.utility_used else "no-utility"
        groups[(r.map_name, r.side, r.site, opening, r.team)].append(r)

    patterns: list[Pattern] = []
    for (map_name, side, site, opening, team), members in groups.items():
        if len(members) < min_rounds:
            continue
        key = f"{map_name}|{side}|{site}|{opening}|{team}"
        patterns.append(
            Pattern(
                key=key,
                description=(
                    f"On {map_name} ({side}), {team} hit {site} "
                    f"opening with {opening} in {len(members)} rounds."
                ),
                rounds=sorted(members, key=lambda r: (r.match_id, r.round_number)),
            )
        )
    return sorted(patterns, key=lambda p: (-len(p.rounds), p.key))


def operator_profile(rounds: list[Round]) -> dict[str, dict[str, float]]:
    """Per-map operator tendency: rounds with operator kills, total kills, win rate."""
    profile: dict[str, dict[str, float]] = {}
    by_map: dict[str, list[Round]] = defaultdict(list)
    for r in rounds:
        by_map[r.map_name].append(r)
    for map_name, members in by_map.items():
        op_rounds = [r for r in members if r.operator_kills > 0]
        profile[map_name] = {
            "rounds": float(len(members)),
            "operator_rounds": float(len(op_rounds)),
            "operator_kills": float(sum(r.operator_kills for r in members)),
            "operator_round_win_rate": (
                sum(1 for r in op_rounds if r.won) / len(op_rounds) if op_rounds else 0.0
            ),
        }
    return profile


def flag_anomalies(rounds: list[Round], z_threshold: float = 2.0) -> list[Anomaly]:
    """Flag rounds whose first-contact timing breaks their own team's pattern."""
    by_team: dict[str, list[Round]] = defaultdict(list)
    for r in rounds:
        if r.first_contact_s is not None:
            by_team[r.team].append(r)
    anomalies: list[Anomaly] = []
    for members in by_team.values():
        if len(members) < 5:
            continue
        timings = [r.first_contact_s for r in members if r.first_contact_s is not None]
        mean = statistics.mean(timings)
        stdev = statistics.pstdev(timings) or 1.0
        for r in members:
            assert r.first_contact_s is not None
            z = (r.first_contact_s - mean) / stdev
            if abs(z) >= z_threshold:
                direction = "much later" if z > 0 else "much earlier"
                anomalies.append(
                    Anomaly(
                        round_=r,
                        reason=(
                            f"First contact at {r.first_contact_s:.0f}s is {direction} "
                            f"than the {mean:.0f}s average (z={z:+.1f})."
                        ),
                        score=abs(z),
                    )
                )
    return sorted(anomalies, key=lambda a: -a.score)


def utility_usage(rounds: list[Round]) -> Counter[str]:
    counter: Counter[str] = Counter()
    for r in rounds:
        counter.update(r.utility_used)
    return counter
