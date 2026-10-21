# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume check (completed)
- [x] **Phase 1** — Data Analysis (column mapping, log schema)
- [x] **Phase 2** — Topology & Control-Logic Discovery
- [x] **Phase 3** — Extraction Planning
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] quantities-quality-agent (skipped per plan)
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation (FAIL — compiler bug)

## Phase 5 Failure Summary
- **Root cause:** Compiler hardcodes `CONCURRENCY_JOIN = "end"` instead of reading `"next"` from spec
- **Impact:** overlapping_steps_per_case bias +59.7% (2.33 vs 1.46 observed)
- **Fix needed:** Patch compiler template to read `control_policies.concurrency_join` from spec
- **All other KPIs within tolerance:** flow time (-1.3%), completed cases (+10.5%), failure rate, variant distribution, utilization
