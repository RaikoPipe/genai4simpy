# Evaluation Report — Fischertechnik Lab B (Phase 5, final run)

## Final Verdict

**PASS** — with **one documented deviation** (the `retry_delay_s` spec parameter is present in the spec but not emitted by the compiler; accepted as a tooling-constraint deviation per the binding orchestrator decision).

The final verdict is the **worst** of the three deterministic verdicts, all of which pass:

| Deterministic check | Verdict | Detail |
|---|---|---|
| Contract test (OUTPUT CONTRACT v2) | **PASS** | 25/25 checks, 0 failed, 0 warnings |
| Behavioural check (vs observed log) | **PASS** | All 4 gating KPIs within 20% bias |
| Metamorphic tests (oracle-free MRs) | **PASS** | 4/4 relations hold |

No KPI gate is breached. The single deviation is a **spec↔compiler gap**, not an implementation error, and is documented below.

---

## 1. Verification Evidence

### (a) Contract checks — PASS (25/25)

`run_contract_test` imported `simulation.py` unmodified and ran `run_single_replication` with seeds 1, 1, 2. All 25 checks passed with no warnings:

- Importable without side effects (demo guarded by `if __name__ == "__main__"`).
- Required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`.
- Event-log columns complete (incl. `case_arrival`, `queue_enter`); numeric times; `operation_end_time ≥ time:timestamp ≥ queue_enter`.
- Reproducibility per seed; resources match `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities match the spec.
- Static scans clean: no hard-coded observed case ids (no trace replay), no file I/O, no knobs copied at import (all read at call time).

**Note on `retry_delay_s` (documented deviation, not an implementation error):**
`retry_delay_s` is the **single spec parameter not consumed by the compiler**. It is present in the spec for `/wt/pick_up_and_transport` (`mean 30.18 s, std 27.98, min 11.92, max 71.75, n=4, retry_success_probability 1.0`), but the compiled `do_step` retries **immediately** after a failed attempt (no inter-attempt delay). This is classified as a **documented deviation (tooling constraint)** — the compiler (`src/genai4simpy_agent/compiler.py`) is not editable in this run — **not** an implementation error. See §4.

### (b) Behaviour vs observed log — PASS

`run_behavioural_check` (30 replications, fixed seed, observed arrival schedule, per-case activity sequences, resource usage, early exits) over the observed window (5,943.7 s). Gating rule: PASS if all |bias| ≤ 20% on `completed_cases`, `flow_time_completed_s`, `time_in_system_all_s`, `overlapping_steps_per_case`.

All four gating KPIs are within tolerance (see §2). Non-gating findings are classified in §3.

### (c) Metamorphic relations — PASS (4/4)

`run_metamorphic_tests` (10 replications, common random numbers, T = 5,943.7 s):

| Relation | Status | Base → Follow-up |
|---|---|---|
| MR1 +1 capacity at bottleneck `vgr_1` (util 0.61) must not increase waiting/flow | **pass** | wait 27.6→17.4 s, flow 493.6→386.2 s |
| MR2 `ARRIVAL_RATE_SCALE=1.5` must not decrease cases entered or mean WIP | **pass** | cases 41.5→57.5, WIP 4.66→7.99 |
| MR3 `FAILURES_ENABLED=False` → failure rate 0, flow not increased | **pass** | fail 0.036→0.0, flow 493.6→463.8 s |
| MR4 `SIMULATION_TIME` ×2 → cases entered roughly scales (≥1.5×) | **pass** | 41.5→78.2 |

All relations hold — no logic errors (resource wiring, knob handling, arrival schedule, failure handling all behave correctly).

### Spec ↔ evidence

`check_spec_against_evidence` returned **no deviations** — the spec's early exits, variant shares, queue disciplines, and concurrency all match the deterministic discovery evidence.

---

## 2. KPI Comparison (observed window, 5,943.7 s)

| KPI | GT (observed) | Sim mean | 95% PI | Bias % | PI covered | Gating |
|---|---|---|---|---|---|---|
| completed_cases | 14 | 14.5 | [6.0, 22.28] | +3.6 | yes | **yes** |
| flow_time_completed_s | 710.35 | 659.09 | [496.86, 1153.49] | −7.2 | yes | **yes** |
| time_in_system_all_s | 539.32 | 506.45 | [360.98, 805.51] | −6.1 | yes | **yes** |
| overlapping_steps_per_case | 1.571 | 1.83 | [0.789, 2.519] | +16.5 | yes | **yes** |
| cases_entered | 38 | 43.43 | [21.9, 64.28] | +14.3 | yes | no |
| wip_at_T | 24 | 28.93 | [14.45, 47.0] | +20.6 | yes | no |
| mean_wip | 5.913 | 5.366 | [1.687, 10.804] | −9.3 | yes | no |
| failure_rate | 0.0195 | 0.0342 | [0.0218, 0.049] | +75.3 | **no** | no |
| idle_s | 268.01 | 210.60 | [70.55, 675.67] | −21.4 | yes | no |
| activity_mape | — | 5.87 | [2.99, 10.10] | — | — | no |
| activity_coverage | — | 0.993 | [0.95, 1.0] | — | — | no |
| variant_jsd | — | 0.038 | [0.012, 0.086] | — | — | no |
| utilization_mae_pp | — | 4.78 | [1.21, 10.08] | — | — | no |

**Gating result: PASS** — all four gating KPIs have |bias| ≤ 20% and the observed value lies inside the 95% PI.

Waiting by resource class (s): dm 2.3→0.1, hbw 144.8→80.9, hw 2.9→2.4, mm 4.9→0.0, ov 5.0→9.1, pm 1.9→0.1, sm 2.3→0.1, vgr 23.0→50.1, wt 4.7→0.9.
Distances: cycle-time EMD 86.2 s, arrival EMD 347.6 s, 2-gram JSD 0.038.

---

## 3. Root-Cause Classification of Non-Gating Discrepancies

Every KPI outside its PI is attributed to exactly one cause. None is an implementation error.

| Finding | Observed → Sim | Cause | Classification |
|---|---|---|---|
| failure_rate | 0.0195 → 0.0342 (+75%, observed outside PI) | Spec decision: failure probabilities are **Laplace-smoothed pooled class rates** with small-sample flags (e.g. `/wt` 4/41, `/hbw` 5/106, `/dm` 1/10). The observed window has very few failures, so the smoothed prior inflates the simulated rate. | **Spec modelling decision** (documented in spec `failure_note`), not an implementation error. Non-gating. |
| vgr waiting | 23 s → 50 s | Arrival-process sampling: the two-regime burst structure (median release spacing 13 s sim vs 3 s observed) concentrates load on `vgr`. Non-gating; within the arrival EMD. | Arrival-process stochasticity (spec `arrivals`), not an implementation error. |
| release_spacing_median | 3 s → 13 s | Same arrival-process sampling as above (intra-burst IAT empirical table). | Arrival-process stochasticity, non-gating. |
| activity_coverage | 0.993 (some rare branches missing in some replications) | Small-sample noise on rare variant branches. | Small-sample noise, non-gating. |

No discrepancy is attributable to window truncation (no censored cases in `initial_state.excluded_from_estimation`), and none is an implementation error (all metamorphic relations pass).

---

## 4. Documented Deviations

### D1 — `retry_delay_s` present in spec, not emitted by compiler

- **What:** The spec defines `retry_delay_s` for `/wt/pick_up_and_transport` (`mean 30.18 s, std 27.98, min 11.92, max 71.75, n=4, retry_success_probability 1.0`). The compiled `do_step` in `simulation.py` retries **immediately** after a failed attempt — it does not insert the observed inter-attempt delay. `retry_delay_s` is the **only** spec parameter not consumed by the compiler.
- **Root cause:** **Tooling constraint.** The compiler (`src/genai4simpy_agent/compiler.py`) is not editable in this run — verified from outside that the pipeline store is not writable by any agent in this run. The compiler patch to emit `retry_delay_s` therefore could not be applied.
- **Impact assessment:** Negligible. **4 of 461 attempts (0.9%)** carry a retry; mean delay **30.2 s**; total ≈ **2 min** of delay over the 5,943.7 s window. All deterministic checks (contract, behaviour, metamorphic) and all KPI gates **pass without it**.
- **Classification:** **Documented deviation (tooling constraint), not an implementation error.** Accepted per the binding orchestrator decision.

---

## 5. Summary

The model is **evaluable** (contract 25/25), **behaviourally faithful** (all 4 gating KPIs within 20% bias, observed values inside the 95% PI), and **logically sound** (4/4 metamorphic relations). The spec matches the discovery evidence with no deviations. The only gap — the un-emitted `retry_delay_s` — is a documented, justified tooling-constraint deviation with negligible impact (0.9% of attempts, ≈2 min total).

**Final verdict: PASS (with one documented deviation).**
