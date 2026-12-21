from __future__ import annotations

from .analysis import cluster_patterns, flag_anomalies, operator_profile, utility_usage
from .models import Round


def coach_report(rounds: list[Round], top_patterns: int = 5) -> str:
    """Template-based coach summary with evidence links.

    Runs at €0 with no API key. An LLM summary can replace the wording
    later; the evidence IDs stay the same so claims remain checkable.
    """
    patterns = cluster_patterns(rounds)[:top_patterns]
    anomalies = flag_anomalies(rounds)[:5]
    operators = operator_profile(rounds)
    utility = utility_usage(rounds).most_common(5)

    lines = ["# ScoutLens coach report", ""]
    lines.append("## Recurring patterns")
    for p in patterns:
        lines.append(
            f"- {p.description} Win rate {p.win_rate:.0%}. "
            f"Evidence: {', '.join(p.evidence[:6])}"
        )
    lines.append("")
    lines.append("## Operator tendencies")
    for map_name, stats in sorted(operators.items()):
        lines.append(
            f"- {map_name}: operator kills in {stats['operator_rounds']:.0f}/"
            f"{stats['rounds']:.0f} rounds, "
            f"{stats['operator_kills']:.0f} kills, "
            f"win rate in operator rounds {stats['operator_round_win_rate']:.0%}."
        )
    lines.append("")
    lines.append("## Most-used utility")
    lines.append(", ".join(f"{name} x{count}" for name, count in utility))
    lines.append("")
    lines.append("## Anomalous rounds (pattern breaks)")
    for a in anomalies:
        lines.append(f"- {a.round_.evidence_id}: {a.reason}")
    return "\n".join(lines) + "\n"
