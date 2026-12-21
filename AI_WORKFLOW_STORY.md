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

## Result

A working VALORANT scouting copilot: recurring patterns, operator
tendencies, utility-placement heatmaps and pattern-breaking rounds,
runnable offline in seconds, with 10 passing tests.
