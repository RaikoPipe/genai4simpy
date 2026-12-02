# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume Check (COMPLETE)
- [x] **Phase 1** — Data Analysis (column mapping, log schema) (COMPLETE)
- [x] **Phase 2** — Topology & Control-Logic Discovery (COMPLETE)
- [x] **Phase 3** — Extraction Planning (COMPLETE)
- [x] **Phase 4** — Parameter Extraction (COMPLETE)
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [ ] quantities-quality-agent (SKIPPED — not needed per extraction plan)
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation (COMPLETE)

## Decision Log
1. [modelling_decision] Spec early_exit_probability values kept as-is for censored cases — 24 incomplete cases are window-truncated observations, not real early exits. Only 4 failure-ending cases are real scrap. (source: context_file)
2. [modelling_decision] Early exit probabilities corrected in simulation code for 8 variants per check_spec_against_evidence evidence — original spec caused 68-106% KPI inflation. (source: tool_evidence)
