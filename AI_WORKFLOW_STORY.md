# Best AI-Powered Workflow Story — ScoutLens (draft)

I built ScoutLens solo, as a Master's student with a €0 budget, so the
workflow had to be fast, verifiable and free to run.

## How AI + JetBrains accelerated the build

1. **Plan first, code second.** I scoped the smallest winning slice:
   pattern clustering, an operator profiler, anomaly flags and a coach
   report where every claim links to evidence round IDs. AI helped turn
   the Category 1 blueprint into a dated build plan that finishes before
   my exam period.
2. **PyCharm as the cockpit.** The project is a plain Python package
   (`src/scoutlens/`) developed in PyCharm, with Junie/Air used for
   refactoring, test generation and docstrings. Keeping the code
   dependency-free means judges can run it offline with no API key.
3. **Verification gates, not vibes.** Every feature landed with pytest
   gates: deterministic sample data, the planted Ascent pattern must be
   found, anomaly scores must clear the threshold, heatmap counts must
   match the events. AI wrote code; tests decided whether it merged.
   This is the same verification-gated approach as my telos agent
   runtime: lock passing steps, never trust unchecked output.
4. **Evidence over summaries.** The coach report is template-based at
   €0, with an LLM wording layer planned — but the evidence IDs stay
   fixed either way, so a coach can always check a claim in the VOD.

## What Junie caught in PyCharm

I asked Junie to review `src/scoutlens/analysis.py` for correctness before
changing any files. The most revealing example was a pattern that neither
team had actually repeated three times. I turned the review into three
regression tests:

1. **Who ran the opening?** `cluster_patterns` ignored team identity.
   With two identical openings from Alpha and one from Beta, the old code
   credited Alpha with all three. The test now expects no pattern at the
   default threshold. At two rounds, only Alpha qualifies, with only its
   own evidence IDs. The grouping tuple and `Pattern.key` both put team last.
2. **Unusual for whom?** `flag_anomalies` compared teams with different
   tempos against one average. It now calculates each team's mean and
   standard deviation from at least five timed rounds. The test checks that
   Alpha's early contact and Beta's late contact rank by score, while Gamma's
   four timed rounds and one missing timing do not qualify.
3. **Missing or immediate?** The GRID loader used `0.0` for both. It now
   leaves `first_contact_s` as `None` when no timed kill is recorded, so
   scoring skips that round. The loader test also checks that a later kill
   cannot overwrite a genuine zero-second first contact.

All three tests failed before the fixes. After the fixes,
`python -m pytest tests -q` reported **14 passed**.

## What the demo shows

The public dashboard and video use bundled synthetic rounds. The video
shows the original grouping bug; the fix above came after recording.
The Cloud9 scouting findings come from a separate local analysis of real
GRID matches. The raw GRID data is not included in the repository, and
the synthetic examples are not evidence of Cloud9's tactics.
