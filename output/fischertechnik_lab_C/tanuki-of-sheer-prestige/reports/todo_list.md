# Simulation Pipeline Todo List

- [x] Phase 0 — Resume Check (COMPLETE)
- [x] Phase 1 — Data Analysis (column_mapping_report + spec `log_schema`)
- [x] Phase — Topology & Control-Logic Discovery (topology_report + spec `resources`, `variants`, `control_policies`)
- [x] Phase 3 — Extraction Planning (extraction_plan_report)
- [x] Phase 4 — Parameter Extraction
  - [x] durations-processing-times-agent (spec `activities`, durations_processing_times_report)
  - [x] inter-arrival-times-agent (spec `arrivals`, inter_arrival_times_report)
  - [x] distribution-fitting-agent (review spec `activities` + `arrivals`, distribution_fitting_report)
- [x] Phase 5 — Code Generation, Verification & Evaluation (evaluation_report)
  - [x] Contract Test: PASS (26/26)
  - [x] Metamorphic Tests: PASS (MR1-MR4)
  - [x] Behavioural Check: PARTIAL FAIL (overlapping_steps_per_case +61% bias due to compiler bug)

## Final Status
**Verdict: PARTIAL PASS** — All checks pass except `overlapping_steps_per_case` due to a one-line compiler bug (`CONCURRENCY_JOIN = "end"` hardcoded instead of reading from spec). All other KPIs within tolerance. Fix requires updating `src/genai4simpy_agent/compiler.py` line 2304.
