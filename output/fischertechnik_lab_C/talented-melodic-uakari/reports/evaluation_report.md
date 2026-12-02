# Evaluation Report — Fischertechnik Lab C SimPy Model

**Phase 5 — SimPy code generation, deterministic verification, and evaluation**
Working directory: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/talented-melodic-uakari/`
Model: `reports/simulation/simulation.py` (compiled from `reports/simulation_spec.json`)

---

## VERDICT: **FAIL**

Status = the WORST of the three deterministic verdicts:

| Check | Verdict |
|---|---|
| (a) Contract test | **PASS** (26/26 checks, 0 failures) |
| (b) Behavioural check vs observed log | **FAIL** (1 of 4 headline KPIs outside tolerance) |
| (c) Metamorphic relations | **PASS** (4/4 relations) |

The model is structurally correct, reproducible, and behaves correctly under perturbation, but it **over-predicts intra-case concurrency** by ~75% on a headline KPI, so the overall verdict is **FAIL**. The cause is a spec-representation limitation (see §5), not an implementation defect.

---

## 1. Contract test (deterministic) — PASS

`run_contract_test`: **passed = true, 26/26 checks, 0 failures.**

Verified: importable without side effects; required symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); all event-log columns incl. `case_arrival` and `queue_enter`; numeric times with `operation_end_time ≥ time:timestamp ≥ queue_enter`; per-seed reproducibility (seeds 1,1,2); resources match `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids (no trace replay); no file I/O; knobs read at run time.

**Warning (non-blocking):** spec activity `/dm/cylindrical_drill` is never emitted in seed 1 — see §5.3.

---

## 2. Behavioural check vs observed log — FAIL

`run_behavioural_check` (30 replications over the observed window).
Rule: PASS if all |bias| ≤ 20% on the 4 headline KPIs; FAIL if any > 50%.

### Headline KPIs

| KPI | Ground truth (observed) | Sim mean | 95% PI | Bias % | In PI? |
|---|---|---|---|---|---|
| completed_cases | 13 | 12.8 | [6.7, 20.3] | **−1.5%** | ✅ |
| flow_time_completed_s | 597.5 | 548.5 | [434.8, 738.2] | **−8.2%** | ✅ |
| time_in_system_all_s | 430.6 | 348.2 | [271.8, 451.9] | **−19.1%** | ✅ |
| overlapping_steps_per_case | 1.462 | 2.558 | [1.631, 3.267] | **+75.0%** | ❌ **outside** |

→ **FAIL**: `overlapping_steps_per_case` bias +75% (> 50% threshold) and the observed value (1.462) falls below the simulated 95% PI lower bound (1.631).

### Supporting KPIs

| KPI | Observed | Sim mean | 95% PI | Bias % |
|---|---|---|---|---|
| cases_entered | 37 | 38.9 | [26.2, 55.0] | +5.0% |
| wip_at_T | 24 | 26.1 | [17.0, 37.8] | +8.6% |
| failure_rate | 0.013 | 0.014 | [0.005, 0.026] | +7.0% |
| mean_wip | 6.07 | 4.08 | [1.86, 7.39] | −32.8% |
| idle_s | 169.5 | 99.3 | [16.3, 261.5] | −41.4% |
| activity_mape | — | 11.7 | [8.0, 16.9] | — |
| activity_coverage | — | 0.933 | [0.892, 0.952] | — |
| variant_jsd | — | 0.051 | [0.010, 0.118] | — |
| utilization_mae_pp | — | 3.80 | [1.75, 6.97] | — |

### Waiting time by resource class (s)

| Class | Observed | Sim | Note |
|---|---|---|---|
| dm | 3.0 | 0.1 | under-predicted (minor) |
| **hbw** | **177.9** | **86.2** | **under-predicted ~2×** |
| hw | 3.1 | 5.2 | ok |
| mm | 4.8 | 0.1 | under-predicted (minor) |
| ov | 5.0 | 1.5 | under-predicted (minor) |
| pm | 3.2 | 0.2 | under-predicted (minor) |
| sm | 2.5 | 0.1 | under-predicted (minor) |
| vgr | 19.4 | 19.7 | ✅ matches |
| wt | 6.5 | 0.2 | under-predicted (minor) |

### Distances
- cycle_time_emd_s = 78.7
- arrival_emd_s = 253.1
- bigram_jsd = 0.102
- release_spacing_median_s: observed 1.6 vs sim 3.0

---

## 3. Metamorphic relations — PASS

`run_metamorphic_tests` (10 replications, common random numbers): **ok = true, 4/4 pass.**

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at bottleneck hbw_2 must not increase waiting/flow | **pass** | wait 31.3 / flow 360.6 | wait 15.1 / flow 358.2 |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | **pass** | 43.6 cases / WIP 5.0 | 54.2 cases / WIP 7.96 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow not increased | **pass** | fail 0.015 / flow 360.6 | fail 0.0 / flow 363.7 |
| MR4: SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | **pass** | 43.6 | 88.1 |

All relations hold: the model responds correctly to capacity, arrival-rate, failure, and horizon perturbations. No logic errors (wrong resource wiring, ignored knob, or replayed arrival schedule) detected.

---

## 4. Spec ↔ code mapping findings

The compiler implemented the spec faithfully. Verified against the code:

- **Resources:** 15 single-capacity machines created from `RESOURCE_CAPACITIES` at call time. `hbw` class → `simpy.PriorityResource` (priority order `["/hbw/store_empty_bucket", "/hbw/unload"]`); `vgr` and all others → FIFO `simpy.Resource`. ✅ matches `control_policies`.
- **Arrivals:** `two_regime_bursts` — burst size categorical [1,2,3,5,9]/[0.3333,0.25,0.0833,0.25,0.0833], intra-burst IAT empirical quantiles (mean 1.974 s), inter-burst gap empirical quantiles (mean 418.827 s), initial burst constant 0.0. `ARRIVAL_RATE_SCALE` divides every IAT/gap. ✅ matches `arrivals` (mixed mean IAT NOT used).
- **Activities:** all 21 with exact spec params/quantiles; 4 parametric + 8 empirical-quantile + 9 bounded-triangular. ✅
- **Failures:** `/hbw/unload` p=0.0541, `/vgr/pick_up_and_transport` p=0.0288, `on_failure=retry` (failed attempt logged as `failure`, retry is a new row). Gated on `FAILURES_ENABLED`. ✅
- **Variants:** 9 variants, per-step resource shares (e.g. WF_102 step 2 vgr_2 0.6 / vgr_1 0.4), per-variant early exits. ✅
- **Concurrency:** per-step `concurrent_with_previous` boolean → background SimPy process forked and joined before the next non-concurrent step. ✅ (but see §5.1 — the boolean over-predicts).
- **parameter_quantity:** not applied as extra scaling — durations are fitted on observed data and already absorb the machine-setting effect (documented in code). Consistent with the durations report.

---

## 5. Discrepancies and likely cause

### 5.1 `overlapping_steps_per_case` +75% (the FAIL) — **spec-representation limitation / modelling decision**

- **Finding:** sim 2.56 vs observed 1.46 (observed outside the sim 95% PI [1.63, 3.27]).
- **Root cause:** the spec encodes intra-case concurrency as a **per-step boolean** `concurrent_with_previous`. Each flagged step deterministically produces one overlap, so a case completing all steps yields 2–3 overlaps (variant-weighted ≈ 2.46; sim 2.56). The observed evidence is **probabilistic**: 1.46 overlapping steps per completed case, overlap in only **81%** of cases, pair counts 17/13/5/4. A boolean cannot express "this pair overlaps with probability ~0.4–0.5 / in ~81% of cases," so the model over-predicts by ~1.7×.
- **Attribution:** This is **not** an implementation error (the compiler implements the spec exactly) and **not** a correctable spec deviation — `check_spec_against_evidence` returns **no deviations**, and the task explicitly mandated these 4 material pairs be concurrent ("the model must not be a strictly sequential chain"). It is therefore a **user-decided modelling choice** whose boolean representation is too coarse to match the observed overlap rate.
- **Resolution path (requires a spec change, out of scope for the compiler):** replace the per-step boolean with a per-pair **concurrency probability** (≈0.4–0.5) or a per-case overlap probability (≈0.81). With such a field the model would be expected to land near 1.46.

### 5.2 hbw waiting under-predicted (86 s vs 178 s) — **secondary, coupled to §5.1**

The hbw priority queue (store_empty_bucket ≻ unload) is implemented correctly, but the over-concurrency from §5.1 changes the arrival pattern at hbw_2, and the observed 178 s hbw wait is not reproduced. Likely a downstream effect of the concurrency representation; would be revisited together with §5.1.

### 5.3 `/dm/cylindrical_drill` never emitted — **spec routing gap (minor)**

`/dm/cylindrical_drill` is defined in `activities` but appears in **no variant's `steps`** (only referenced in WF_1106's `early_exit_after`, which can never fire because the step is absent). Hence it is never simulated (activity_coverage 0.933). Minor; does not affect headline KPIs.

### 5.4 Borderline / small-sample (within PI, no action)

- **variant_jsd 0.051** (just above the 0.05 flag) — small-sample noise in the 9-variant mix.
- **mean_wip −32.8% / idle_s −41.4%** — within PI; driven by per-variant early-exit probabilities (small samples, 2–6 cases/variant) and the burst/gap arrival process.
- **release_spacing_median 3.0 vs 1.6 s** — within-burst IAT quantile-table sampling; minor.
- **wt/dm/mm/ov/pm/sm waiting** under-predicted by a few seconds each — minor, within the noise of the bursty arrival timing.

---

## 6. Summary

The SimPy model is **structurally sound and deterministic**: it passes the full contract (26/26) and all four metamorphic relations, reproduces throughput (completed cases −1.5%), flow time (−8.2%), time-in-system (−19.1%), failure rate (+7%), and vgr queueing (19.7 vs 19.4 s) within tolerance, and is fully reproducible per seed.

It is graded **FAIL** solely because `overlapping_steps_per_case` is over-predicted by +75% (sim 2.56 vs observed 1.46, outside the 95% PI). The cause is that the spec models intra-case concurrency as a deterministic per-step boolean, which cannot represent the observed probabilistic overlap (1.46 overlaps/case, 81% of cases). This is a **spec-representation limitation / modelling decision**, not an implementation bug — the compiler faithfully implements the spec, and `check_spec_against_evidence` reports no deviations.

**Recommended next step (spec change, then recompile):** add a per-pair concurrency probability (≈0.4–0.5) or per-case overlap probability (≈0.81) to the spec's variant steps, and re-run the behavioural check. This is expected to bring `overlapping_steps_per_case` into tolerance and likely improve the hbw waiting KPI as well.
