# Evaluation Report — Fischertechnik Lab A (two-line workpiece processing)

**Model:** `reports/simulation/simulation.py` (2337 lines, deterministic compiler output from the typed spec)
**Window:** 2021-07-06 15:08:27.9 → 16:01:31.1 UTC, horizon 3183.202249 s
**Iterations:** 1 (compile → verify). No recompile needed: the model is a faithful, verbatim compilation of the spec and every KPI gap traces to a user-bound spec decision, not an implementation defect.

---

## 1. Overall verdict

**Status: FAIL** (worst of the three deterministic verdicts)

| Deterministic check | Verdict | Notes |
|---|---|---|
| Contract test (OUTPUT CONTRACT v2) | **PASS** | 25/25 checks, 0 failed, 0 warnings |
| Behavioural check vs observed log (30 reps) | **FAIL** | 4 of 4 headline KPIs outside tolerance (bias > 50%) |
| Metamorphic tests (oracle-free, CRN) | **PASS** | 4/4 relations |

The model is **structurally and logically correct** (contract + metamorphic both pass) and is a **faithful implementation of the spec**. The behavioural FAIL is **not a code error**: it is caused by spec-level modelling decisions that the user explicitly bound (no early exits, WIP=0, a single intra-case concurrency pair, role-based VGR pinning, two-phase bursty arrivals). Those decisions make the simulated system more "throughput-y" than the observed 53-minute window, which was heavily backlogged (15 of 18 cases still in WIP at T). Per the evaluation rules, a failing deterministic check is reported as failing and is not weakened or tuned away.

---

## 2. Contract test (OUTPUT CONTRACT v2) — PASS 25/25

Evidence: `reports/evidence/contract_test.json`

- Importable without side effects; demo guarded by `if __name__ == "__main__"`.
- `run_single_replication(seed)` seeds `random`/`np.random`/`default_rng`, builds env + all 15 resources from `RESOURCE_CAPACITIES` **inside** the call, runs `env.run(until=SIMULATION_TIME)`, returns one event-log DataFrame. No file I/O, no cross-call state.
- All 15 resources present at capacity 1; activity/variant vocabulary matches the spec exactly.
- Knobs `ARRIVAL_RATE_SCALE` and `FAILURES_ENABLED` read at call time (not copied at import).
- No hard-coded observed case ids (generated `case_{i}`), no trace replay.
- Event-log columns present and ordered: `case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state`; `operation_end_time ≥ time:timestamp ≥ queue_enter`.

---

## 3. Metamorphic tests (oracle-free, common random numbers) — PASS 4/4

Evidence: `reports/evidence/metamorphic_tests.json`

| Relation | Base | Follow-up | Status |
|---|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 (util 0.85) must not increase wait/flow | wait 54.0 s, flow 1074 s | wait 20.5 s, flow 603 s | **pass** (decreased) |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | 20.4 cases, WIP 7.96 | 28.7 cases, WIP 13.06 | **pass** (increased) |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | fail 0.038, flow 1074 s | fail 0.0, flow 901 s | **pass** |
| MR4 SIMULATION_TIME×2 → cases entered roughly scales (≥1.5×) | 20.4 | 33.5 (≈1.6×) | **pass** |

Conclusion: knobs are honored, resources are wired to the correct concrete names, arrivals are **generated** (not replayed from the log), and the WF_104/WF_108 `/hbw/store_empty_bucket ∥ /ov/burn` concurrency join is correct.

---

## 4. Behavioural check vs observed log (30 replications) — FAIL

Evidence: `reports/evidence/behavioural_check.json`
Rule: PASS if all |bias| ≤ 20% on the four headline KPIs; FAIL if any > 50%.

| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | PI covered |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 17.0 | [15, 19] | **+466.7** | no |
| **flow_time_completed_s** | 656.4 | 1227.5 | [935.5, 1549.8] | **+87.0** | no |
| **time_in_system_all_s** | 660.5 | 1115.0 | [832.0, 1395.2] | **+68.8** | no |
| **overlapping_steps_per_case** | 1.667 | 0.256 | [0.0, 0.67] | **−84.7** | no |
| cases_entered | 18 | 20.7 | [17.2, 24.3] | +15.2 | yes |
| wip_at_T | 15 | 3.7 | [0, 9] | −75.1 | no |
| failure_rate | 0.042 | 0.042 | [0.024, 0.063] | +1.8 | yes |
| mean_wip | 7.09 | 8.36 | [5.5, 11.4] | +17.8 | yes |
| activity_mape | — | 10.7 | [4.1, 20.0] | — | — |
| variant_jsd | — | 0.149 | [0.079, 0.261] | — | — |
| utilization_mae_pp | — | 8.1 | [5.6, 10.5] | — | — |

Waiting by resource class (observed vs sim, s): **hbw 289 vs 51**, **vgr 26 vs 139**, sm 2.7 vs 3.7, ov 6.2 vs 1.9, mm 6.2 vs 0.1, wt 5.5 vs 0.5, hw 3.9 vs 0.3, dm 4.1 vs 0.1.
Distances: cycle-time EMD 578.2 s, arrival EMD 294.6 s, bigram JSD 0.056.

---

## 5. Spec ↔ code findings

The compiler output was inspected line-by-line against the spec. **No deviations** — the code implements the spec verbatim:

- **Arrivals:** two-phase `two_regime_bursts` — initial burst of exactly 8 (intra-burst IAT from the empirical quantile table), then steady-state bursts (size categorical {1:0.5714, 2:0.2857, 3:0.1429}, intra-burst IAT quantiles, inter-burst gap triangular loc 93.406 / scale 706.550 / c 0.2915, mean 377.458 s). All IATs/gaps divided by `ARRIVAL_RATE_SCALE`. The mixed 134.2 s mean IAT is **not** used. ✔
- **Variants:** 9 routings with the spec probabilities; no early exits (`early_exit_probability` 0 everywhere); canonical warehouse-return tail on every variant. ✔
- **Resources / VGR roles:** 15 resources at capacity 1; per-step `resources` pinning honoured (first transport → vgr_2, all subsequent → vgr_1). ✔
- **Service times:** per-activity samplers — `empirical_quantiles` via `np.interp`, `triang` via `scipy.stats.triang`, `constant` fixed. ✔
- **Failures:** per-activity Bernoulli retry (`/hbw/store_empty_bucket` 0.1333, `/vgr` 0.0909, `/hbw/unload` 0.0588, else 0); a failed attempt logs a `failure` row then retries; `FAILURES_ENABLED=False` disables all failures. ✔
- **Control policies:** hbw = `PriorityResource` with order `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`; vgr = FIFO. ✔
- **Intra-case concurrency:** single pair `/hbw/store_empty_bucket ∥ /ov/burn` on WF_104/WF_108, joined before the next non-concurrent step. ✔
- **Initial state:** WIP=0, no in-progress cases. ✔

---

## 6. Remaining discrepancies and likely cause

Every KPI outside tolerance is attributed to a **user-bound spec decision** (cause class b — a spec decision to revisit), not an implementation error (a) or small-sample noise (c). The observed value is far outside the PI in each case, so noise is ruled out.

| Discrepancy | Likely cause (spec element) |
|---|---|
| completed_cases +467%, wip_at_T −75%, flow_time +87%, time_in_system +69% | **`arrivals` + `window.horizon_s` + `initial_state`.** The arrival model releases ~20.7 cases over 3183 s and the system drains them (~17 complete), but the observed window has only 18 entered, **3 completed, 15 still in WIP at T** — a heavy backlog/truncation the spec does not encode (wip_at_start=0, cases_in_progress=[]). The observed "3 done / 15 in WIP" pattern is a window-truncation/backlog effect. |
| overlapping_steps_per_case −85% (0.256 vs 1.667) | **`variants[].steps[].concurrent_with_previous` + `control_policies.intra_case_concurrency`.** The spec encodes only one concurrent pair on two p=0.0667 variants; the observed 1.67 overlaps/case implies much broader intra-case parallelism (e.g. VGR transport overlapping the next machine step) that the spec does not model. |
| hbw wait 289 s (obs) vs 51 s (sim); vgr wait 26 s (obs) vs 139 s (sim) | **`control_policies` (hbw priority) + per-step `resources` VGR pinning.** Role-based pinning concentrates load on vgr_1 (util 0.85, the MR1 bottleneck), creating vgr congestion the observed log does not show, while the observed hbw queue depth (289 s) is not reproduced by the spec's hbw priority order + arrival pattern. |
| variant_jsd 0.149, activity_coverage 0.95 | **`variants[].probability`** (9-way split, three at 0.0667) against a small observed sample (n≈18); rare branches under-sampled per replication. Secondary. |

**Note on `check_spec_against_evidence`:** it flags 12 of 18 observed cases ending inside the window without the terminal activity as "early exits" (observed early-exit probability 0.5–1.0 per variant vs spec 0.0). This is **overridden by the user's binding decision** — "No early exits: the warehouse-return tail is canonical for every variant; cases lacking it in the log are window-truncated, not optional." The spec is kept at `early_exit_probability = 0.0` and this is reported as a modelling decision, not corrected.

---

## 7. Assumptions / decisions recorded

1. **No early exits** (user-bound): the warehouse-return tail is canonical for every variant; the 12 in-window cases that lack it are treated as window-truncated, not optional. This directly drives the completed_cases / wip_at_T / flow_time gaps.
2. **Initial WIP = 0, no left censoring** (user-bound): the observed 15-case WIP backlog at T is not seeded, so the model cannot reproduce the observed in-window throughput.
3. **Single intra-case concurrency pair** (`/hbw/store_empty_bucket ∥ /ov/burn`, WF_104/WF_108 only) (user-bound): broader intra-case parallelism is not modelled, driving the overlapping_steps gap.
4. **Role-based VGR assignment** (vgr_2 first / vgr_1 rest) (user-bound): concentrates vgr_1 load and inverts the observed hbw-vs-vgr waiting profile.
5. **Two-phase bursty arrivals** with the specified burst/gap mixture (user-bound): releases ~20.7 cases over the window vs 18 observed.
6. **Per-activity Bernoulli retry** with eventual success (unified 418/401 class); 3 of 8 observed failures have no observed retry in the window — `on_failure='retry'` retained as a modelling assumption.
7. **Single pooled VGR transport distribution** (vgr_1+vgr_2, n=50) per binding context; the vgr_1/vgr_2 variance split is a modelling-stage flag, not a separate distribution.
8. **Outliers kept** (no documented data-quality defect); small-n activities use the fitting-gate fallbacks (triangular/constant/empirical quantiles).

---

## 8. Conclusion

The SimPy model is a **correct, faithful, deterministic implementation of the typed spec**: it passes the contract test (25/25) and all four metamorphic relations, and it runs cleanly. It **fails the behavioural check** because the user-bound spec decisions (no early exits, WIP=0, a single concurrency pair, role-based VGR pinning, two-phase arrivals) produce a system that is more throughput-oriented than the observed 53-minute window, which was heavily backlogged. These are **spec-level modelling decisions to revisit**, not implementation defects, and were not tuned away per the evaluation rules.

**Verdict: FAIL** (behavioural). Contract: PASS. Metamorphic: PASS.
