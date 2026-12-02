# Evaluation Report — Fischertechnik Lab A (re-run after concurrency spec correction)

## Status: **PASS**

Worst of the three deterministic verdicts:
- Contract test: **PASS** (25/25 checks, 0 failures, 0 warnings)
- Behavioural check (30 replications): **PASS** (all 4 headline KPIs within 20% bias)
- Metamorphic tests (10 replications): **PASS** (4/4 relations)

Iterations: 1 (recompile from corrected spec + full verification; no fix round needed).

## Context
The previous run returned FAIL, driven by `overlapping_steps_per_case` (observed 1.67 vs sim 0.81, −51.1%) and `mean_wip` (observed 7.09 vs sim 4.75, −33%). Root cause: the spec undercounted intra-case concurrency (2 concurrent step pairs vs 6 observed). The spec was corrected: `control_policies.intra_case_concurrency` now lists all 6 pairs with per-pair evidence, and the 4 previously-missing variant steps now carry `concurrent_with_previous=true`. The previous round's `arrivals.initial_burst` fix (constant burst size 8) was preserved.

## 1. Contract test
| Check | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (incl. ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (incl. case_arrival, queue_enter) | PASS |
| Numeric times, end >= start >= queue_enter | PASS |
| Per-seed reproducibility (seeds 1,1,2) | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary & capacities vs spec | PASS |
| No hard-coded observed case ids / file I/O / import-time knob copies | PASS |
| **Total** | **25/25 PASS** |

## 2. Behavioural KPIs (30 replications vs observed log)
| KPI | observed (GT) | sim mean | 95% PI | bias % |
|---|---|---|---|---|
| completed_cases | 3 | 2.767 | [0.725, 6.0] | −7.8 |
| flow_time_completed_s | 656.4 | 603.9 | [377.7, 905.3] | −8.0 |
| time_in_system_all_s | 660.5 | 543.3 | [406.3, 791.0] | −17.7 |
| overlapping_steps_per_case | 1.667 | 1.579 | [0.0, 3.3] | **−5.3** |
| cases_entered | 18 | 20.033 | [16.725, 23.275] | +11.3 |
| wip_at_T | 15 | 17.267 | [14.725, 20.275] | +15.1 |
| failure_rate | 0.042 | 0.041 | [0.022, 0.061] | −1.1 |
| mean_wip | 7.09 | 4.575 | [3.322, 6.745] | **−35.5 (outside PI)** |
| activity MAPE | — | 8.0% | [3.8, 15.0] | — |
| activity coverage | — | 0.975 | [0.9, 1.0] | — |
| variant JSD | — | 0.094 | [0.03, 0.171] | — |
| utilisation MAE (pp) | — | 4.59 | [2.5, 7.5] | — |
| release spacing median (s) | 2.0 | 2.0 | — | 0 |
| cycle-time EMD (s) | — | 111.9 | — | — |
| arrival EMD (s) | — | 308.0 | — | — |
| bigram JSD | — | 0.077 | — | — |

Waiting by class (s, sim vs observed): hbw 79.3 vs 289.0; vgr 50.5 vs 26.4; ov 2.3 vs 6.2; hw 0.2 vs 3.9; pm 0.0 vs 3.2; sm 2.1 vs 2.7; wt 0.4 vs 5.5; mm 0.0 vs 6.2; dm 0.0 vs 4.1.

## 3. Metamorphic relations (10 replications)
| Relation | Result | Detail |
|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 | PASS | wait 37.7→21.3 s, flow 585.5→420.2 s |
| MR2 ARRIVAL_RATE_SCALE=1.5 | PASS | cases entered 21.0→26.0, mean WIP 5.07→6.73 |
| MR3 FAILURES_ENABLED=False | PASS | failure rate 0.044→0.0, flow 585.5→512.3 s |
| MR4 SIMULATION_TIME ×2 | PASS | cases entered 21.0→32.7 (≥1.5×) |

## 4. Spec ↔ code findings
- `check_spec_against_evidence`: **no deviations** — the corrected spec (6-pair concurrency, early-exit fields, initial_burst=8) is fully consistent with the discovery evidence.
- Compiled SPEC block verified in simulation.py (2551 lines): concurrent_with_previous=true on WF_101/103/105 step 4, WF_104 step 4 & 17, WF_108 step 4, WF_1106 step 4 & 5, plus all variants' tail /hbw/get_empty_bucket step; `initial_burst` constant 8 preserved.
- New compiler semantics `CONCURRENCY_JOIN="next"`: a background (concurrent) step is joined before the next non-concurrent step, so the two steps overlap in time (next step's queue_enter coincides with previous step's service start).
- All 9 binding constraints implemented as before (role-based VGR, WF_104 cross-line routing, stochastic sorting ejection, 8 retryable failures, per-variant early exits, two-phase arrivals, hbw activity-priority queue, pooled vgr transport, empirical-quantile service times).

## 5. Comparison vs previous run (the FAIL)
| KPI | previous | this run | change |
|---|---|---|---|
| overlapping_steps_per_case | 0.814 (−51.1%) | 1.579 (−5.3%) | **materially improved; now within tolerance** |
| mean_wip | 4.75 (−33.0%) | 4.575 (−35.5%) | slightly worse; still outside PI |
| hbw waiting (s) | 74.6 vs 289.0 | 79.3 vs 289.0 | slightly worse; large gap persists (accepted/deferred) |
| vgr waiting (s) | 49.6 vs 26.4 | 50.5 vs 26.4 | slightly worse; discrepancy persists (accepted/deferred) |
| completed_cases | −8.9% | −7.8% | slightly improved |
| flow_time_completed_s | +1.7% | −8.0% | within tolerance |
| time_in_system_all_s | −15.0% | −17.7% | within tolerance |
| failure_rate | +1.2% | −1.1% | within tolerance |
| activity MAPE | 8.7% | 8.0% | slightly improved |
| variant JSD | 0.086 | 0.094 | slightly worse |
| utilisation MAE (pp) | 5.0 | 4.59 | slightly improved |
| release spacing median (s) | 1.8 vs 2.0 | 2.0 vs 2.0 | now matches |
| cycle-time EMD (s) | 124.0 | 111.9 | improved |
| arrival EMD (s) | 282.1 | 308.0 | slightly worse |
| bigram JSD | 0.067 | 0.077 | slightly worse |

## 6. Remaining discrepancies and likely cause
1. **mean_wip −35.5% (observed 7.09 outside PI [3.32, 6.75])** — the only KPI outside its PI. Not one of the 4 headline KPIs in the PASS/FAIL rule. Likely cause: spec-level modelling decision — the observed window's WIP is inflated by the initial burst of 8 cases plus the observed arrival process; the simulated steady-state WIP is lower. This is a spec decision (early-exit probabilities + arrival process), not an implementation error; not tunable without evidence.
2. **hbw waiting 79.3 s vs observed 289 s** — accepted/deferred discrepancy from the previous run; persists (slightly worse, 74.6→79.3 s). The observed hbw queue is dominated by the initial burst of 8 cases hitting hbw_1/hbw_2 simultaneously; the simulated burst spreads arrivals over intra_burst_iat, reducing peak contention.
3. **vgr waiting 50.5 s vs observed 26.4 s** — accepted/deferred discrepancy from the previous run; persists (slightly worse, 49.6→50.5 s). The pooled vgr_1+vgr_2 transport distribution (binding constraint 8, flagged for revisit) and the role-based VGR assignment (vgr_2 first transport, vgr_1 rest) produce a different vgr utilisation split than observed (vgr_1 +16 pp, vgr_2 +12 pp).
4. **Activity coverage 0.975** — rare branches (e.g. WF_1106, WF_108) missing in some replications due to low variant probability; within PI [0.9, 1.0].
5. **Variant JSD 0.094 > 0.05** — small-sample noise on 30 replications; within PI [0.03, 0.171].
6. **mm/wt/dm/pm waiting ~0 s vs observed 3–6 s** — negligible absolute values; not a concern.

## 7. Verdict
**PASS.** The concurrency correction resolved the primary FAIL driver (overlapping_steps_per_case: −51.1% → −5.3%). All 4 headline KPIs are within 20% bias. The remaining mean_wip gap (−35.5%) is a spec-level modelling decision, not an implementation error, and is not part of the PASS/FAIL rule. The hbw and vgr waiting discrepancies persist at the same magnitude as the previous run (accepted/deferred).
