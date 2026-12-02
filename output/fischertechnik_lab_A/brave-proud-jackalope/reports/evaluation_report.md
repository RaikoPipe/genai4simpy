# Evaluation Report — Fischertechnik Lab SimPy Model

**Overall verdict: FAIL** (worst of the three deterministic verdicts: contract PASS, behavioural **FAIL**, metamorphic PASS)

Model: `reports/simulation/simulation.py` (compiled from the finalised typed spec).
Window: 2021-07-06 15:08:27.914 → 16:01:31.117 UTC, T = 3183.202 s.
Iterations: 1 (compile + full verification). No spec changes made — every KPI gap traces to a user binding decision, not an implementation error.

---

## 1. Deterministic verdicts

| Check | Verdict | Detail |
|---|---|---|
| Contract (OUTPUT CONTRACT v2) | **PASS** | 25/25 checks, 0 failed, 0 warnings. Importable without side effects; all required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns incl. `case_arrival`/`queue_enter`; time invariants `operation_end_time ≥ time:timestamp ≥ queue_enter`; per-seed reproducibility (seeds 1,1,2); 15 resources at capacity 1; activity/variant vocabulary + capacities match spec; no trace replay / file I/O / import-time knob copies. |
| Behavioural (vs observed log, 30 reps) | **FAIL** | Rule: PASS if all \|bias\| ≤ 20% on the 4 headline KPIs, FAIL if any > 50%. Sole driver: `completed_cases` bias **+63.3%** (> 50%). The other three headline KPIs are within 20%. |
| Metamorphic (common random numbers, 10 reps) | **PASS** | All 4 relations hold (see §4). |

---

## 2. Behavioural KPI table (30 replications)

| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | In PI? |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 4.9 | [1.73, 8.0] | **+63.3** | yes |
| flow_time_completed_s | 656.4 | 701.8 | [426.3, 1169.6] | +6.9 | yes |
| time_in_system_all_s | 660.5 | 617.1 | [371.7, 1053.9] | −6.6 | yes |
| overlapping_steps_per_case | 1.667 | 1.773 | [0.29, 3.09] | +6.4 | yes |
| cases_entered | 18 | 21.07 | [10.45, 34.1] | +17.0 | yes |
| wip_at_T | 15 | 16.17 | [6.45, 31.28] | +7.8 | yes |
| mean_wip | 7.09 | 5.23 | [1.48, 12.97] | −26.2 | yes |
| failure_rate | 0.0417 | 0.114 | [0.078, 0.147] | **+173.3** | **no** |
| activity_mape | — | 13.35 | [6.30, 25.02] | — | — |
| activity_coverage | — | 0.967 | [0.85, 1.0] | — | — |
| variant_jsd | — | 0.084 | [0.027, 0.205] | — | — |
| utilization_mae_pp | — | 7.32 | [1.75, 15.58] | — | — |

Waiting by resource class (s):

| class | observed | sim |
|---|---|---|
| dm | 4.1 | 0.3 |
| hbw | 289.0 | 42.4 |
| hw | 3.9 | 0.5 |
| mm | 6.2 | 0.0 |
| ov | 6.2 | 3.1 |
| pm | 3.2 | 0.5 |
| sm | 2.7 | 3.1 |
| vgr | 26.4 | 62.9 |
| wt | 5.5 | 0.5 |

Distances: cycle-time EMD 163.1 s, arrival EMD 409.5 s, 2-gram JSD 0.104. Median case-release spacing: observed 2.0 s vs sim 51.9 s.

---

## 3. Attribution of the FAIL (completed_cases +63.3%)

`completed_cases = cases_entered − wip_at_T`. Sim: 21.07 − 16.17 = 4.9. Observed: 18 − 15 = 3. The gap decomposes into two **user binding decisions**, both of which push the sim to complete more cases:

1. **Arrival model over-arrives (21.07 vs 18 entered, +17%).** The `two_regime_bursts` model (empirical burst-size categorical, empirical-quantile intra-burst IAT, triang inter-burst gap) is a binding user decision, explicitly flagged *provisional* (7 bursts / 11 intra-burst IATs / 6 gaps in a 53-min window). Sampling the triang inter-burst gap (mean 377.5 s) over 3183 s yields ≈ 8.4 bursts × 2.57 cases ≈ 21 cases, vs the 7 bursts / 18 cases actually observed. This is a spec decision, not a code error — the arrival loop in `simulation.py` matches the spec's `two_regime_bursts` definition exactly (verified on inspection).

2. **`early_exit_probability = 0` for all variants.** Binding user decision ("right-censored cases are window truncation, not scrap"). With no early exits, every entered case runs its full routing to the terminal `/hbw/store`, so the sim completes all cases that the flow time allows. `check_spec_against_evidence` flags the tension: **12 of 18 observed cases end inside the window without the terminal activity, but `detect_censoring` marks only 3 as right-censored** — i.e. the evidence reads 12 as mid-process terminations (early exits), which the spec deliberately does not model. Modelling the observed ~67% early-exit rate would materially reduce completed cases toward the observed 3.

**Note on magnitude:** the observed completed count is only 3, so a ~2-case difference produces a large *percentage* bias (63%) even though the observed value (3) lies inside the sim's 95% PI [1.73, 8.0]. The FAIL is a small-count artefact amplified by the two spec decisions above.

Per the binding-decision rule, neither the arrival model nor `early_exit_probability` was changed; both are reported here as **modelling decisions to revisit**.

---

## 4. Metamorphic relations (10 replications, common random numbers)

| Relation | Status | Base → Follow-up |
|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 must not increase waiting/flow | **pass** | wait 22.4→16.2 s, flow 574.5→480.3 s |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | **pass** | entered 19.3→27.0, WIP 4.13→6.56 |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | **pass** | fail 0.124→0.0, flow 574.5→393.4 s |
| MR4 SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | **pass** | 19.3→39.3 |

All relations hold — no logic errors (resource wiring, knob handling, arrival schedule, failure path all behave correctly).

---

## 5. Spec ↔ code findings

Code was inspected against the spec; **no implementation errors found**:
- **Arrivals:** `two_regime_bursts` loop matches the spec assumption verbatim (sample burst size → release first immediately, subsequent after fresh `intra_burst_iat` → wait fresh `inter_burst_gap`); both IAT and gap divided by `ARRIVAL_RATE_SCALE`.
- **Queue discipline:** `hbw_2` = `simpy.PriorityResource` with `priority_order [/hbw/store, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/unload]`; `hbw_1` and `vgr` = FIFO `simpy.Resource`. Matches `control_policies`.
- **Retry:** on failure the attempt is logged as its own `lifecycle:state='failure'` row and the same activity is re-run as a new instance (new row) — matches the binding retry policy for both 418 and 401. `FAILURES_ENABLED=False` forces `p_fail=0`.
- **Concurrency:** `concurrent_with_previous` steps run as background processes joined before the next non-concurrent step — matches the spec's intra-case concurrency pairs.
- **Service-time sampling:** `empirical_quantiles` via `np.interp(u, quantile_probs, quantiles)`; `triang` via `scipy.stats.triang.rvs` — matches the spec assumptions.
- **Knobs:** `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED` read at call time inside `run_single_replication`; resources built from `RESOURCE_CAPACITIES` inside the call; no import-time simulation work.

---

## 6. Remaining discrepancies and likely cause

| Discrepancy | Likely cause | Class |
|---|---|---|
| completed_cases +63.3% (FAIL driver) | Arrival model over-arrives (21 vs 18) **and** `early_exit_probability=0` (12/18 observed mid-process terminations not modelled) | Spec decision (user binding) — revisit |
| failure_rate +173% (0.114 vs 0.0417, outside PI) | Laplace smoothing `(f+1)/(n+2)` assigns non-zero failure probability to zero-failure activities (e.g. `/pm/punch_gill` 0.333, `/dm/*` 0.25, `/mm/transport_from_to` 0.25, `/hbw/store` 0.20) vs raw 8/192 = 0.0417 | Spec decision (documented assumption) — revisit |
| median release spacing 51.9 s vs 2.0 s | Inter-burst-gap triang (mean 377.5 s) dominates the median; observed spacing is burst-dominated | Spec decision (provisional arrival model) |
| hbw waiting 42 s vs 289 s; vgr waiting 63 s vs 26 s | hbw activity-priority dispatch + pooled vgr service-time table; small observed counts | Spec decision / small sample |
| variant JSD 0.084 > 0.05 | Uniform 2/18 mix vs small observed sample (n=18) | Small-sample noise |
| activity coverage 0.967 | Rare branches not hit in some replications | Small sample |

---

## 7. Summary

The model is **contractually and structurally sound**: it passes all 25 contract checks and all 4 metamorphic relations, and the code faithfully implements every spec element (arrival loop, hbw_2 activity-priority / hbw_1 & vgr FIFO dispatch, retry-as-new-instance, intra-case concurrency, service-time sampling). The single behavioural FAIL is `completed_cases` (+63.3%), which is **not an implementation error** — it is the combined effect of two binding user decisions: the provisional `two_regime_bursts` arrival model (over-arrives 21 vs 18 cases) and `early_exit_probability = 0` (which does not model the 12/18 observed mid-process terminations that `detect_censoring` distinguishes from the 3 genuinely right-censored cases). The observed completed count is only 3, so a ~2-case difference yields a large percentage bias even though the observed value sits inside the sim's 95% PI. Secondary gaps (failure_rate +173% from Laplace smoothing, release-spacing median, hbw/vgr waiting, variant JSD) are likewise spec decisions or small-sample effects. **Verdict: FAIL** on the deterministic behavioural rule, attributable to spec modelling decisions to revisit rather than to the generated code.
