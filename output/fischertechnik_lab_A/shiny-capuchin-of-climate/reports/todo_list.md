# Simulation Pipeline Todo List

- [x] **Phase 0** — Resume check (completed)
- [x] **Phase 1** — Data Analysis (column mapping, log schema)
- [x] **Phase 2** — Topology & Control-Logic Discovery
- [x] **Phase 3** — Extraction Planning
- [x] **Phase 4** — Parameter Extraction
  - [x] durations-processing-times-agent
  - [x] inter-arrival-times-agent
  - [x] quantities-quality-agent (SKIPPED per plan)
  - [x] distribution-fitting-agent
- [x] **Phase 5** — SimPy Code Generation, Verification & Evaluation

## Summary

**Status: PARTIAL** — All contract and metamorphic tests passed. One behavioural KPI outside tolerance.

| KPI | Observed | Sim | Bias |
|-----|----------|-----|------|
| completed_cases | 3.0 | 2.93 | -2.2% ✓ |
| flow_time_completed_s | 656.4s | 614.3s | -6.4% ✓ |
| overlapping_steps/case | 1.67 | 1.83 | +10.0% ✓ |
| failure_rate | 0.042 | 0.045 | +7.6% ✓ |
| time_in_system_all_s | 660.5s | 437.2s | -33.8% ✗ |

**Remaining gap**: `time_in_system_all_s` bias attributed to the `two_regime_bursts` arrival model specification (inter-burst gap mean=397s produces median release spacing of 135s vs observed 2s). Logged as modelling_decision — not an implementation error.

**All reports and spec sections written successfully.**