# Pipeline TODO — fischertechnik_lab_A (liberal-cuddly-mink)

- [x] Phase 0 — Resume check (fresh run, start at Phase 1)
- [x] Phase 1 — Data analysis: column mapping report + spec `log_schema` (576 rows, 18 cases, 20 activities, 15 resources)
- [x] Phase 2 — Topology & control-logic discovery: topology report + spec `resources`, `variants`, `control_policies`, `initial_state`, `assumptions`
- [x] Phase 3 — Extraction planning: extraction plan report (CONFIRMED; all 4 extraction agents deployed)
- [x] Phase 4 — Parameter extraction: durations, inter-arrivals, quantities/quality, distribution fitting (all reports + spec `activities`/`arrivals` finalised; early-exit deviations justified as window truncation per context)
- [x] Phase 5 — SimPy code generation, verification & evaluation (evaluation_report written; contract 25/25 PASS, metamorphic 4/4 PASS, behavioural FAIL attributed to spec-level truncation/concurrency decisions — kept per context file, logged as modelling_decision)
