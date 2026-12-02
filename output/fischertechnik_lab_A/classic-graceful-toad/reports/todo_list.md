# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume check (DONE)
- [x] **Phase 1** — Data Analysis (column mapping, log schema)
- [x] **Phase 2** — Topology & Control-Logic Discovery
- [x] **Phase 3** — Extraction Planning
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] quantities-quality-agent (SKIPPED - not applicable)
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation

## Phase 5 Verdict: PARTIAL

### Results Summary
- **Contract Test:** PASS (25/25)
- **Behavioural Check:** PARTIAL (4 KPIs outside 20% tolerance)
- **Metamorphic Tests:** PASS (4/4)
- **Spec vs Evidence:** No deviations

### Key Behavioural Gaps (spec-level, not implementation bugs)
| KPI | Observed | Sim Mean | Bias |
|-----|----------|----------|------|
| completed_cases | 3 | 3.9 | +30% |
| time_in_system_all_s | 660s | 520s | -21% |
| overlapping_steps_per_case | 1.67 | 1.0 | -40% |
| mean_wip | 7.1 | 4.7 | -34% |

### Root Causes
1. Early exit probabilities truncate cases before concurrent step pairs
2. Extraneous hbw hand-off delays (~236s) not modelled (documented as non-resource-contention)
3. Burst size distribution (50% size-1) inflates release spacing
