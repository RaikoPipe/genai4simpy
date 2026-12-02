# Simulation Pipeline Todo List

- [x] Phase 0 — Resume Check (COMPLETE)
- [x] Phase 1 — Data Analysis (column_mapping_report + spec `log_schema`)
- [x] Phase 2 — Topology & Control-Logic Discovery (topology_report + spec `resources`, `variants`, `control_policies`)
- [x] Phase 3 — Extraction Planning (extraction_plan_report)
- [x] Phase 4 — Parameter Extraction
  - [x] durations-processing-times-agent → spec `activities`, `durations_processing_times_report`
  - [x] inter-arrival-times-agent → spec `arrivals`, `inter_arrival_times_report`
  - [x] quantities-quality-agent → SKIPPED (no relevant data)
  - [x] distribution-fitting-agent → spec `activities` + `arrivals` review, `distribution_fitting_report`
- [x] Phase 5 — Code Generation, Verification & Evaluation (evaluation_report)
  - [x] Contract Test: PASSED (26/26)
  - [x] KPIs: 3/4 within tolerance (completed_cases +10.5%, flow_time -1.3%, time_in_system -10.7%)
  - [ ] Behavioural Check: FAIL — CONCURRENCY_JOIN bug in compiler
  - [ ] MR1: FAIL — caused by same CONCURRENCY_JOIN bug

**BLOCKER**: Compiler template at `src/genai4simpy_agent/compiler.py` hardcodes `CONCURRENCY_JOIN = "end"` instead of reading `"next"` from spec. Fix requires editing the compiler template which is not accessible in the current filesystem. Manual fix needed: change line ~2304 to `CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "end")`.
