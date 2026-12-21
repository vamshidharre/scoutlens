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

Sample data is deterministic and bundled, so judges can run everything
offline. A GRID export loader maps real match data onto the same
`Round` contract in `src/scoutlens/models.py`.

## Layout

- `src/scoutlens/models.py` — Round / Pattern / Anomaly data contract
- `src/scoutlens/analysis.py` — pattern clustering, operator profiler, anomaly flags
- `src/scoutlens/report.py` — coach report with evidence links
- `src/scoutlens/sample_data.py` — deterministic offline sample data
- `tests/` — pytest gates
