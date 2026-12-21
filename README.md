# ScoutLens — VALORANT Tactical Scouting Copilot

Category 1 entry for the Cloud9 x JetBrains: Sky's The Limit Hackathon.
Built solo by Vamshidhar Reddy Enugala with JetBrains PyCharm.

ScoutLens turns round-level match data into coach-ready scouting:
recurring opponent patterns (site hits + opening utility), operator
tendencies per map, utility usage, and anomalous rounds that break the
opponent's pattern — every claim linked to evidence round IDs so a
coach can verify it in the VOD.

## Run it (no API key, no cost)

```bash
python -m pytest tests -q          # verification gates
PYTHONPATH=src python -m scoutlens # print a coach report on sample data
```

**Synthetic demo:** The command above, the public dashboard and the demo
video use the same deterministic synthetic sample. Judges can reproduce
the examples offline. They do not describe Cloud9 or any real opponent.

**Real GRID findings:** The Cloud9 findings come from a separate local run
on official GRID match data. The loader maps those events to the same
`Round` model, but the raw match data is not distributed with ScoutLens.

## Junie review and regression tests

The [PyCharm review with Junie](AI_WORKFLOW_STORY.md) led to three fixes:

- `cluster_patterns` groups by map, side, site, opening utility and team.
  Two Alpha rounds and one Beta round cannot form a three-round pattern.
- `flag_anomalies` calculates the mean and standard deviation separately
  for each team with at least five timed rounds, then ranks all flags by score.
- When GRID records no timed kill, `first_contact_s` stays `None`. Missing
  timings count toward neither the minimum nor the baseline. A genuine
  zero-second contact still counts.

**All 14 tests pass**, including three regression tests in
`tests/test_analysis.py` and `tests/test_grid_loader.py` covering these cases.

## Layout

- `src/scoutlens/models.py` — Round / Pattern / Anomaly data contract
- `src/scoutlens/analysis.py` — pattern clustering, operator profiler, anomaly flags
- `src/scoutlens/report.py` — coach report with evidence links
- `src/scoutlens/sample_data.py` — deterministic offline sample data
- `tests/` — pytest gates
