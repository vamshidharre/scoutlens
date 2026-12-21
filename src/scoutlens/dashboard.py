from __future__ import annotations

import html

from .analysis import cluster_patterns, flag_anomalies, operator_profile, utility_usage
from .models import Round
from .sample_data import generate_utility_events
from .utility_map import UtilityEvent, render_heatmap_svg

_CSS = """
body{font-family:system-ui,sans-serif;margin:2rem;background:#0f1420;color:#e8ecf4}
h1{color:#ff4655}.card{background:#1a2132;border-radius:12px;padding:1rem 1.25rem;margin:1rem 0}
table{border-collapse:collapse;width:100%}td,th{padding:.4rem .6rem;text-align:left;border-bottom:1px solid #2a3350}
.ev{color:#8ab4ff;font-family:monospace;font-size:.85em}
"""


def render_dashboard(rounds: list[Round], utility_events: list[UtilityEvent] | None = None) -> str:
    """Self-contained HTML dashboard — no server, no cost, opens in any browser."""
    patterns = cluster_patterns(rounds)[:8]
    anomalies = flag_anomalies(rounds)[:8]
    operators = operator_profile(rounds)
    utility = utility_usage(rounds).most_common(8)

    pattern_rows = "".join(
        f"<tr><td>{html.escape(p.description)}</td><td>{p.win_rate:.0%}</td>"
        f"<td class='ev'>{html.escape(', '.join(p.evidence[:6]))}</td></tr>"
        for p in patterns
    )
    operator_rows = "".join(
        f"<tr><td>{html.escape(m)}</td><td>{s['operator_rounds']:.0f}/{s['rounds']:.0f}</td>"
        f"<td>{s['operator_kills']:.0f}</td><td>{s['operator_round_win_rate']:.0%}</td></tr>"
        for m, s in sorted(operators.items())
    )
    anomaly_rows = "".join(
        f"<tr><td class='ev'>{html.escape(a.round_.evidence_id)}</td>"
        f"<td>{html.escape(a.reason)}</td></tr>"
        for a in anomalies
    )
    utility_text = ", ".join(f"{html.escape(n)} x{c}" for n, c in utility)
    events = utility_events if utility_events is not None else generate_utility_events()
    heatmaps = "".join(render_heatmap_svg(events, m) for m in sorted(operators))

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>ScoutLens — VALORANT scouting report</title><style>{_CSS}</style></head>
<body>
<h1>ScoutLens</h1>
<p>VALORANT tactical scouting: recurring patterns, operator tendencies and
pattern-breaking rounds, each linked to evidence round IDs.</p>
<div class="card"><h2>Recurring patterns</h2>
<table><tr><th>Pattern</th><th>Win rate</th><th>Evidence</th></tr>{pattern_rows}</table></div>
<div class="card"><h2>Operator tendencies</h2>
<table><tr><th>Map</th><th>Operator rounds</th><th>Kills</th><th>Win rate</th></tr>{operator_rows}</table></div>
<div class="card"><h2>Most-used utility</h2><p>{utility_text}</p></div>
<div class="card"><h2>Utility placement heatmaps</h2>{heatmaps}</div>
<div class="card"><h2>Anomalous rounds</h2>
<table><tr><th>Round</th><th>Why it stands out</th></tr>{anomaly_rows}</table></div>
</body></html>
"""
