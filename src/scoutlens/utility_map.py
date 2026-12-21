from __future__ import annotations

import html
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class UtilityEvent:
    """One utility placement on a map, coordinates normalised to 0..1."""

    map_name: str
    utility: str
    x: float
    y: float
    round_id: str


def heatmap_grid(events: list[UtilityEvent], map_name: str, cells: int = 8) -> list[list[int]]:
    """Aggregate placements for one map into a cells x cells density grid."""
    grid = [[0] * cells for _ in range(cells)]
    for e in events:
        if e.map_name != map_name:
            continue
        col = min(cells - 1, max(0, int(e.x * cells)))
        row = min(cells - 1, max(0, int(e.y * cells)))
        grid[row][col] += 1
    return grid


def hottest_zones(events: list[UtilityEvent], map_name: str, top: int = 3) -> list[tuple[str, int]]:
    """Most common utility types in the densest area of a map."""
    grid = heatmap_grid(events, map_name)
    if not any(any(row) for row in grid):
        return []
    cells = len(grid)
    best = max(
        ((grid[r][c], r, c) for r in range(cells) for c in range(cells)),
    )
    _, br, bc = best
    counter: Counter[str] = Counter()
    for e in events:
        if e.map_name != map_name:
            continue
        if int(e.y * cells) == br and int(e.x * cells) == bc:
            counter[e.utility] += 1
    return counter.most_common(top)


def render_heatmap_svg(events: list[UtilityEvent], map_name: str, cells: int = 8) -> str:
    """Inline SVG heatmap for the dashboard. No external assets."""
    grid = heatmap_grid(events, map_name, cells)
    peak = max((max(row) for row in grid), default=0) or 1
    size = 320
    cell = size / cells
    rects = []
    for r in range(cells):
        for c in range(cells):
            intensity = grid[r][c] / peak
            if intensity == 0:
                fill = "#141b2c"
            else:
                # VALORANT red scale
                red = int(70 + 185 * intensity)
                fill = f"rgb({red},40,55)"
            rects.append(
                f'<rect x="{c * cell:.0f}" y="{r * cell:.0f}" width="{cell:.0f}" '
                f'height="{cell:.0f}" fill="{fill}" stroke="#0f1420"/>'
            )
            if grid[r][c]:
                rects.append(
                    f'<text x="{c * cell + cell / 2:.0f}" y="{r * cell + cell / 2 + 4:.0f}" '
                    f'fill="#fff" font-size="12" text-anchor="middle">{grid[r][c]}</text>'
                )
    zones = ", ".join(f"{html.escape(u)} x{n}" for u, n in hottest_zones(events, map_name))
    return (
        f"<h3>{html.escape(map_name)}</h3>"
        f'<svg width="{size}" height="{size}" role="img" '
        f'aria-label="Utility placement heatmap for {html.escape(map_name)}">'
        + "".join(rects)
        + f"</svg><p>Hottest zone utility: {zones or 'no data'}</p>"
    )
