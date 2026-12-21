from __future__ import annotations

import random

from .models import Round
from .utility_map import UtilityEvent

_MAPS = ["Ascent", "Lotus", "Haven"]
_UTILITY = ["smoke", "flash", "recon", "molly", "wall"]


def generate_sample_rounds(seed: int = 7, matches: int = 6) -> list[Round]:
    """Deterministic sample data so judges can run ScoutLens offline.

    Replace with a GRID export loader for real match data; the Round shape
    is the contract both paths share.
    """
    rng = random.Random(seed)
    rounds: list[Round] = []
    for m in range(matches):
        map_name = _MAPS[m % len(_MAPS)]
        for n in range(1, 25):
            side = "attack" if n <= 12 else "defence"
            # Planted pattern: Ascent attack usually hits A opening with smoke.
            if map_name == "Ascent" and side == "attack" and rng.random() < 0.7:
                site, opening = "A", "smoke"
            else:
                sites = ["A", "B", "mid"] if map_name == "Ascent" else ["A", "B", "C"]
                site = rng.choice(sites)
                opening = rng.choice(_UTILITY)
            utility = (opening,) + tuple(rng.sample(_UTILITY, rng.randint(0, 2)))
            first_contact = rng.gauss(38, 9)
            if rng.random() < 0.04:  # planted anomaly: very late contact
                first_contact = rng.gauss(85, 5)
            rounds.append(
                Round(
                    match_id=f"sample-match-{m + 1}",
                    round_number=n,
                    map_name=map_name,
                    team="Opponent",
                    side=side,
                    site=site,
                    first_contact_s=round(max(5.0, first_contact), 1),
                    utility_used=utility,
                    operator_kills=1 if rng.random() < 0.18 else 0,
                    won=rng.random() < 0.52,
                )
            )
    return rounds


# Rough site centres per map in normalised coordinates, for sample placements.
_SITE_CENTRES = {
    "Ascent": {"A": (0.78, 0.22), "B": (0.22, 0.78), "mid": (0.5, 0.5)},
    "Lotus": {"A": (0.25, 0.25), "B": (0.5, 0.55), "C": (0.78, 0.78)},
    "Haven": {"A": (0.2, 0.2), "B": (0.5, 0.5), "C": (0.8, 0.8)},
}


def generate_utility_events(seed: int = 7) -> list[UtilityEvent]:
    """Utility placements derived from the sample rounds, clustered by site."""
    rng = random.Random(seed + 1)
    events: list[UtilityEvent] = []
    for r in generate_sample_rounds(seed=seed):
        centre = _SITE_CENTRES.get(r.map_name, {}).get(r.site, (0.5, 0.5))
        for utility in r.utility_used:
            events.append(
                UtilityEvent(
                    map_name=r.map_name,
                    utility=utility,
                    x=min(1.0, max(0.0, rng.gauss(centre[0], 0.07))),
                    y=min(1.0, max(0.0, rng.gauss(centre[1], 0.07))),
                    round_id=r.evidence_id,
                )
            )
    return events
