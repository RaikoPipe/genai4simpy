# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume Check (COMPLETE)
- [x] **Phase 1** — Data Analysis (column_mapping_report, spec `log_schema`)
- [x] **Phase 2** — Topology & Control-Logic Discovery (topology_report, spec `resources`, `variants`, `control_policies`)
- [x] **Phase 3** — Extraction Planning (extraction_plan_report)
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent → spec `activities`, durations_processing_times_report
  - [x] inter-arrival-times-agent → spec `arrivals`, inter_arrival_times_report
  - [x] quantities-quality-agent → quantities_quality_report
  - [x] distribution-fitting-agent → spec review, distribution_fitting_report
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation (evaluation_report) — PARTIAL

## Final Status: PARTIAL
- Contract: 26/26 ✓
- Metamorphic: 4/4 ✓
- KPIs: 3/4 within 20% tolerance
- Known gap: `time_in_system_all_s` at -31.1% bias (structural limitation of parametric arrival model with bursty data)