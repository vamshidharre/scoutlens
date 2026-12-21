from __future__ import annotations

import random

from .models import Round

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
