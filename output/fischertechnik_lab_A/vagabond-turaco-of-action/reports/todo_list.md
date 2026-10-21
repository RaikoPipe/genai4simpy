# Simulation Pipeline Todo List

- [x] Phase 0 — Resume Check (COMPLETE)
- [x] Phase 1 — Data Analysis (column_mapping_report + spec `log_schema`)
- [x] Phase 2 — Topology & Control-Logic Discovery (topology_report + spec `resources`, `variants`, `control_policies`)
- [x] Phase 3 — Extraction Planning (extraction_plan_report)
- [x] Phase 4 — Parameter Extraction
  - [x] durations-processing-times-agent → spec `activities`, `durations_processing_times_report`
  - [x] inter-arrival-times-agent → spec `arrivals`, `inter_arrival_times_report`
  - [x] distribution-fitting-agent → reviews/finalises spec `activities` + `arrivals`, `distribution_fitting_report`
- [x] Phase 5 — Code Generation, Verification & Evaluation (evaluation_report)

## Pipeline Status: COMPLETE (PARTIAL)
- All 26 contract checks: PASS
- All 4 metamorphic relations: PASS
- Behavioural KPIs: PARTIAL (3 KPIs exceed ±20% tolerance due to spec-level modeling decisions)
- No spec-vs-evidence deviations found
