# Simulation Pipeline Todo List

- [x] Phase 0 — Resume Check (COMPLETE)
- [x] Phase 1 — Data Analysis (column_mapping_report + spec `log_schema`)
- [x] Phase 2 — Topology & Control-Logic Discovery (topology_report + spec `resources`, `variants`, `control_policies`)
- [x] Phase 3 — Extraction Planning (extraction_plan_report)
- [x] Phase 4 — Parameter Extraction
  - [x] durations-processing-times-agent → spec `activities`, `durations_processing_times_report`
  - [x] inter-arrival-times-agent → spec `arrivals`, `inter_arrival_times_report`
  - [x] quantities-quality-agent → SKIPPED (no relevant columns)
  - [x] distribution-fitting-agent → spec `activities` + `arrivals` review, `distribution_fitting_report`
- [x] Phase 5 — Code Generation, Verification & Evaluation (evaluation_report — FAIL)

## Phase 5 Result: FAIL

**Root Cause:** Compiler bug — `CONCURRENCY_JOIN` hardcoded as `"end"` instead of reading `control_policies.concurrency_join_mode = "next"` from the spec.

**Impact:**
- Behavioural FAIL: `overlapping_steps_per_case` bias +59.7% (sim 2.33 vs observed 1.46)
- Metamorphic FAIL: MR1 — adding capacity increases flow time (333→403s)

**All other KPIs pass:**
- Contract Test: PASSED (26/26)
- Completed cases: +10.5% bias (within PI)
- Flow time: -1.3% bias
- Failure rate: +5.4% bias
- Activity MAPE: 10.9%
- Variant JSD: 0.045

**Fix Required:** Edit `src/genai4simpy_agent/compiler.py` to read `control_policies.concurrency_join_mode` from the spec and emit the corresponding `CONCURRENCY_JOIN` constant instead of hardcoding `"end"`.
