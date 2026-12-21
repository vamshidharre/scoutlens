from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Round:
    """One played round from a match export (GRID-shaped, simplified)."""

    match_id: str
    round_number: int
    map_name: str
    team: str
    side: str  # "attack" | "defence"
    site: str  # "A" | "B" | "C" | "mid"
    first_contact_s: float | None  # None = no timed kill recorded
    utility_used: tuple[str, ...] = ()
    operator_kills: int = 0
    won: bool = False

    @property
    def evidence_id(self) -> str:
        return f"{self.match_id}#r{self.round_number}"


@dataclass
class Pattern:
    """A recurring tactical pattern found by clustering rounds."""

    key: str
    description: str
    rounds: list[Round] = field(default_factory=list)

    @property
    def frequency(self) -> float:
        return len(self.rounds)

    @property
    def win_rate(self) -> float:
        if not self.rounds:
            return 0.0
        return sum(1 for r in self.rounds if r.won) / len(self.rounds)

    @property
    def evidence(self) -> list[str]:
        return [r.evidence_id for r in self.rounds]


@dataclass
class Anomaly:
    round_: Round
    reason: str
    score: float
