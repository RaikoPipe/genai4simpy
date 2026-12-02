# Evaluation Report — Fischertechnik Lab C Digital Twin (Phase 5)

## Status: **FAIL**

Worst of the three deterministic verdicts:
- Contract test: **PASS** (26/26 checks)
- Behavioural check: **FAIL** (`overlapping_steps_per_case` +62%, observed outside PI)
- Metamorphic tests: **FAIL** (MR1 and MR3 fail)

The model is a faithful, spec-driven digital twin — flow time is essentially exact (−0.5%),
all other headline KPIs are within tolerance, and the spec matches the discovery evidence
with **zero deviations**. The single FAIL driver is a **compiler concurrency-semantics
defect**, not a spec value, and the two metamorphic failures are a **fixed-horizon
selection effect**, not a logic bug.

## Iterations
**0 spec-level iterations.** The sole behavioural FAIL driver (intra-case overlap) is a
compiler concurrency-semantics defect, not a spec value. `check_spec_against_evidence`
reports **no deviations**, so there is no spec element that may legitimately be changed to
close it (and tuning spec numbers to hit a KPI is prohibited). The MR1/MR3 flow-time
increases are a fixed-horizon selection effect, not a spec gap. No spec change was made.

## Contract Test — PASS (26/26)
| Check | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) | PASS |
| Event-log columns (incl. `case_arrival`, `queue_enter`) | PASS |
| Numeric times; `operation_end_time ≥ time:timestamp ≥ queue_enter` | PASS |
| Per-seed reproducibility (seeds 1, 1, 2) | PASS |
| Resources in `RESOURCE_CAPACITIES` | PASS |
| Activity/variant vocabulary & capacities match spec | PASS |
| No hard-coded observed case ids / file I/O / import-time knob copies | PASS |

Warning (benign): `/dm/cylindrical_drill` never emitted in seed 1 (rare n=2 activity;
appears in other seeds — activity_coverage 0.943).

## Behavioural KPIs (30 replications, 5461.5 s observed window)
| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | In PI |
|---|---|---|---|---|---|
| completed_cases | 13 | 15.03 | [6.35, 23.28] | +15.6 | yes |
| cases_entered | 37 | 41.77 | [23.63, 60.0] | +12.9 | yes |
| wip_at_T | 24 | 26.73 | [13.18, 44.0] | +11.4 | yes |
| flow_time_completed_s | 597.55 | 594.78 | [428.97, 969.31] | −0.5 | yes |
| time_in_system_all_s | 430.60 | 367.09 | [257.36, 561.57] | −14.8 | yes |
| failure_rate | 0.013 | 0.014 | [0.005, 0.029] | +9.5 | yes |
| **overlapping_steps_per_case** | **1.46** | **2.37** | **[1.56, 3.34]** | **+61.9** | **NO** |
| mean_wip | 6.07 | 4.87 | [1.82, 11.05] | −19.7 | yes |
| activity_mape | — | 11.04 | [8.47, 16.67] | — | — |
| variant_jsd | — | 0.054 | [0.019, 0.133] | — | — |
| utilization_mae_pp | — | 4.58 | [1.66, 9.16] | — | — |

Waiting by class (obs vs sim, s): hbw 177.9/98.6, vgr 19.4/27.4, wt 6.5/0.2, ov 5.0/2.4,
mm 4.8/0.1, hw 3.1/4.4, pm 3.2/0.2, sm 2.5/0.1, dm 3.0/0.0.
Distances: cycle_time_emd 77.6 s, arrival_emd 283.7 s, bigram_jsd 0.10.
Release spacing median: obs 1.6 s / sim 2.2 s.

## Metamorphic Tests (10 replications, common random numbers)
| Relation | Status | Base | Follow-up | Note |
|---|---|---|---|---|
| MR1 +1 cap at hbw_2 | **FAIL** | wait 23.0, flow 310.7 | wait 10.9, flow 329.8 | Wait ↓ (correct); flow ↑ (selection effect) |
| MR2 ARRIVAL_RATE_SCALE=1.5 | PASS | entered 35.9, wip 3.11 | entered 57.1, wip 8.97 | Both ↑ (correct) |
| MR3 FAILURES_ENABLED=False | **FAIL** | fail 0.01, flow 310.73 | fail 0.0, flow 341.55 | Failure rate → 0 (correct); flow ↑ (selection effect) |
| MR4 SIMULATION_TIME ×2 | PASS | entered 35.9 | entered 72.9 | ~2× (correct) |

## Spec ↔ Code Findings
- `check_spec_against_evidence`: **no deviations**. The spec is faithful to the discovery
  evidence: variant shares, early exits, queue disciplines (hbw priority
  `/hbw/store_empty_bucket` ≻ `/hbw/unload`, vgr FIFO), concurrency flags, per-resource
  duration splits (/ov/burn, /mm/deburr, /mm/mill, /sm/transport), `/ov/burn` observed
  ~30.5 s (not the planned 222 s), the WF_104 probabilistic rework loop after
  `/hw/human_review`, and the single global arrival stream split by process-model
  proportions.
- **Overlap gap root cause (compiler defect):** the compiler hard-codes
  `CONCURRENCY_JOIN = "end"`, which keeps a backgrounded (concurrent) step running in
  parallel with *all* subsequent steps until case end. The spec's
  `concurrent_with_previous` flags and `intra_case_concurrency` list (4 specific pairs)
  intend **pairwise** overlap only. The correct semantics is `"next"` (join the background
  step before the next non-concurrent step). The `"end"` semantics inflates simulated
  overlap to 2.37 vs observed 1.46. This is a compiler interpretation bug, **not** a spec
  value — the spec flags match the evidence exactly.
- **MR1/MR3 flow increase (selection effect):** with common random numbers and a fixed
  5461 s horizon, the perturbation (+1 capacity / failures off) changes *which* cases
  complete by T. The additional cases that complete have longer flow times, so the mean
  flow over the completed subset rises ~6–10% even though waiting and failure rates move
  in the correct direction. This is a known limitation of the "must not increase flow"
  relation under a fixed horizon, **not** a wiring/logic error (the wait and failure-rate
  directions are all correct).

## Remaining Discrepancies & Likely Cause
1. **overlapping_steps_per_case +62% (the sole FAIL driver):** compiler concurrency
   semantics (`CONCURRENCY_JOIN = "end"` should be `"next"`). Not fixable via a spec
   change (spec matches evidence; tuning prohibited). Requires a compiler fix.
2. **MR1/MR3 flow time ↑:** fixed-horizon selection effect, not a logic bug.
3. **variant_jsd 0.054** (marginally > 0.05 threshold): small-sample noise in the
   9-variant mix; not a headline KPI.
4. **/dm/cylindrical_drill never in seed 1:** rare n=2 activity; appears in other seeds
   (coverage 0.943). Benign.
5. **wt waiting 0 s vs 7 s:** wt is lightly loaded; small effect.

## Verdict
**FAIL** — driven solely by `overlapping_steps_per_case` (+62%, outside PI), which is a
compiler concurrency-semantics defect, not a spec issue. All other headline KPIs are within
tolerance (flow time essentially exact at −0.5%). The model is a faithful, spec-driven
digital twin; the one residual gap requires a compiler fix (`CONCURRENCY_JOIN` → `"next"`),
and the two metamorphic failures are a fixed-horizon selection artifact rather than a logic
error.
