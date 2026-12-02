# Evaluation Report — Fischertechnik Lab A SimPy Discrete-Event Simulation

**Model:** `reports/simulation/simulation.py` (2506 lines, compiled from the typed simulation spec)
**Data:** `eventlog_cleaned.parquet` (18 cases, 9 variants, 15 resources, ~3183 s window)
**Iterations:** 2 compiler rounds (round 1 = initial compile; round 2 = recompile after change request)

---

## STATUS: **FAIL**

Overall status = the WORST of the three deterministic verdicts:

| Deterministic check | Verdict |
|---|---|
| Contract test (`run_contract_test`) | **PASS** (25/25) |
| Behavioural check (`run_behavioural_check`, 30 reps) | **FAIL** |
| Metamorphic tests (`run_metamorphic_tests`, 10 reps) | **FAIL** (MR3) |

The model is structurally sound (contract-clean, reproducible, no trace replay, correct resource wiring, correct queue disciplines, correct service-time samplers) but **does not reproduce the observed arrival structure**, which cascades into the throughput/completion KPIs and one metamorphic relation. The root cause is a **compiler gap**, not a spec error or a model-logic error that the coding agent can fix within compiler mode.

---

## 1. Contract test — PASS (25/25)

`run_contract_test`: **passed**, 25 checks, 0 failed, 0 warnings.
- Importable without side effects; demo guarded by `if __name__ == "__main__"`.
- Required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES` (15 resources, all capacity 1), `SIMULATION_TIME` (3183.202249), `ARRIVAL_RATE_SCALE` (1.0), `FAILURES_ENABLED` (True).
- Event-log columns exact: `case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state`.
- Times numeric, `operation_end_time >= time:timestamp >= queue_enter`; reproducible per seed (1,1,2).
- Activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids, no file I/O, knobs read at call time.

---

## 2. Behavioural check — FAIL (30 replications)

Rule: PASS if all |bias| ≤ 20% on `[completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]`; FAIL if any > 50%.

| KPI | observed (GT) | sim mean | 95% PI | bias % | in PI |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 12.0 | [9, 15.55] | **+300.0** | **no** |
| cases_entered | 18 | 19.4 | [11.7, 28.6] | +7.8 | yes |
| wip_at_T | 15 | 7.4 | [0.7, 15.0] | −50.7 | yes |
| flow_time_completed_s | 656.4 | 778.3 | [540.6, 1416.8] | +18.6 | yes |
| time_in_system_all_s | 660.5 | 690.5 | [443.8, 1201.0] | +4.6 | yes |
| failure_rate | 0.042 | 0.041 | [0.011, 0.066] | −2.5 | yes |
| overlapping_steps_per_case | 1.667 | 1.293 | [0.62, 1.90] | −22.4 | yes |
| mean_wip | 7.09 | 5.23 | [1.9, 12.6] | −26.2 | yes |
| release_spacing_median_s | 2.0 | 71.5 | — | — | — |

Supporting: activity MAPE 11.2%, activity coverage 0.973, variant JSD 0.097, utilisation MAE 6.8 pp, cycle-time EMD 194 s, arrival EMD 454.6 s, bigram JSD 0.056.

Waiting by class (observed vs simulated, s):

| class | observed | sim |
|---|---|---|
| hbw | 289.0 | 38.5 |
| vgr | 26.4 | 62.4 |
| sm | 2.7 | 6.3 |
| wt | 5.5 | 0.3 |
| mm | 6.2 | 0.0 |
| dm | 4.1 | 0.1 |
| hw | 3.9 | 0.3 |
| ov | 6.2 | 2.0 |
| pm | 3.2 | 0.1 |

Largest utilisation deviations (pp): vgr_1 20, hbw_1 17, sm_1 12.

**Verdict: FAIL** — driven by `completed_cases` (+300%, > 50% threshold).

### Note on `completed_cases` ground truth
The observed "3" is the count of cases that finished the terminal activity `/hbw/store` **inside the 3183 s window**. The other 15 cases were still in process at window end (wip_at_T = 15). This is a window-truncation effect, not a model target of "only 3 should ever complete." The simulation, running the same 18-case workload to the same horizon, completes 12 — the gap is dominated by the arrival-structure mismatch below, not by a wrong completion policy.

---

## 3. Metamorphic tests — FAIL (10 replications)

| Relation | Status | base | followup |
|---|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 must not increase waiting/flow | **pass** | wait 17.7, flow 596.0 | wait 10.8, flow 520.6 |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | **pass** | cases 17.0, wip 3.72 | cases 31.0, wip 11.72 |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow time not increased | **FAIL** | fail 0.038, flow 596.0 | fail 0.0, flow 627.4 |
| MR4 SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | **pass** | 17.0 | 38.3 |

**MR3 fails because the `retry_delay` is not applied.** With failures ON, a failed attempt retries *immediately* (no 26.53 s gap), so the failures-ON flow time (596 s) is *lower* than failures-OFF (627 s) — backwards. Once the 26.53 s `retry_delay` is inserted between the `failure` row and the retry, failures-ON flow time becomes ≥ failures-OFF and MR3 passes.

---

## 4. Root-cause attribution (every out-of-PI KPI → exactly one cause)

### A. `arrivals` — PRIMARY two-phase model not honoured (DOMINANT cause) — **compiler gap**
The compiler's arrival generator dispatches on the **top-level** `arrivals.model` enum, which is `"two_regime_bursts"` (kept only for schema compatibility). It therefore runs the **generic burst path** (`burst_size` categorical + `intra_burst_iat` + `inter_burst_gap` triang) and **never reads** `arrivals.primary_model` (`two_phase_binding`), `phase1_initial_burst`, or `phase2_steady_state`.

Consequences vs the binding two-phase structure:
- **No fixed 8-case initial burst** spread over [0, 6.905798] s → `release_spacing_median_s` sim 71.5 s vs observed 2.0 s; arrival EMD 454.6 s.
- **No fixed 10-case steady state** driven by the 9 empirical IATs `[1751.328, 2.359, 0.812, 138.298, 0.687, 93.406, 5.531, 2.0, 280.906]` (mean 252.8 s). The generic path keeps emitting bursts for the whole horizon (mean gap 377.5 s), so the released count is unbounded by the 18-case workload → `cases_entered` sim 19.4 (wide PI) vs 18; `completed_cases` sim 12 vs observed 3.
- **Variant mix** sampled per-case from uniform 1/9 rather than the binding "exactly 2 per variant, 18 total" → variant JSD 0.097 (> 0.05).

This single cause drives: `completed_cases`, `cases_entered`, `release_spacing`, arrival EMD, `variant JSD`, and most waiting/utilisation deviations (hbw 38.5 vs 289 s, vgr 62.4 vs 26.4 s).

**Why it is a compiler gap, not a spec error:** the spec is internally correct — `primary_model = "two_phase_binding"` with the full `phase1_initial_burst` + `phase2_steady_state` + `variant_mix` is present, and the spec's own `model_note`/`flags` state the generic `two_regime_bursts` is a *documented alternative only*. The compiler implements the spec's top-level enum literally and has **no code path** for the two-phase structure (its arrival loops are infinite `while True` generators with no two-phase branch). The coding agent confirmed it can **only** recompile from the spec (`compile_spec_to_simulation`) and has **no tool to hand-edit `simulation.py` or the compiler**, so it cannot add the two-phase branch. A recompile reproduces the bug.

### B. `activities[*].retry_delay` — not applied on retry — **compiler gap**
`do_step` (lines 2390–2410) retries a failed attempt **immediately** after logging the `failure` row; it never applies the `retry_delay` (constant 26.53 s) before re-requesting the resource. Binding constraint 5 requires: failed attempt → log `failure` row → wait `retry_delay` → retry the same activity → log `success` row. The missing 26.53 s gap under-states flow time, distorts failure-retry timing (secondary contributor to `flow_time_completed_s` +18.6% and `overlapping_steps_per_case` −22.4%), and is the direct cause of the **MR3 metamorphic failure**. The spec already carries `retry_delay = 26.53` on all three failure-capable activities; the compiler simply never reads it.

### C. `control_policies` / `arrivals` — waiting-time shape (secondary, expected to improve with A)
- **hbw waiting** sim 38.5 s vs observed 289 s: the observed hbw delay is dominated by extraneous hand-off/transport/release delay (spec assumption: "64% overall, driven by hbw mean 289 s, p90 924 s"), which is a *release/arrival-timing* effect, not queueing. Fixing the arrival model (A) is the primary lever; the priority queue itself is implemented correctly.
- **vgr waiting** sim 62.4 s vs observed 26.4 s: over-generation (A) increases vgr contention.
- **overlapping_steps_per_case** sim 1.293 vs observed 1.667: the `concurrent_with_previous` overlap is implemented (background process joined before the next non-concurrent step), but the missing `retry_delay` (B) and the arrival pattern (A) reduce the realised overlap.

---

## 5. Spec ↔ code findings

| Spec element | Status in code | Handling |
|---|---|---|
| `arrivals.primary_model = two_phase_binding` (phase1 burst of 8 over [0,6.905798] s; phase2 10 cases from 9 empirical IATs) | **NOT honoured** | Compiler dispatches on top-level `model`=`two_regime_bursts` and uses the generic burst path. The two-phase fields are present in the embedded SPEC but never read. |
| `arrivals.variant_mix` "exactly 2 per variant, 18 total" | **Partially** | Variants sampled per-case from uniform 1/9 `vprob`; not the fixed 2-per-variant assignment. |
| `activities[*].retry_delay` (constant 26.53 s) | **NOT applied** | Retry is immediate; the 26.53 s gap is not inserted. |
| `arrivals.phase1_initial_burst.intra_burst_iat_observed_s` / `phase2_steady_state.interarrival.values_s` | **NOT read** | Only the generic `intra_burst_iat`/`inter_burst_gap` are used. |
| Sorting ejection position uniform {1,2,3} | Not sampled | Spec says it does not change routing; no code path samples it (no observable KPI effect). |
| `burn_workpiece_size` deterministic per variant | Not a duration modifier | Pooled `/ov/burn` distribution used as-is (per binding rule 9); size lookup present in SPEC but not applied to duration. |

**Implemented correctly (verified in code):**
- **Resources:** 15 `simpy.Resource`/`PriorityResource`, all capacity 1, built inside `run_single_replication` from `RESOURCE_CAPACITIES`.
- **hbw priority queue:** `simpy.PriorityResource` with priority = index in `priority_order` `["/hbw/store","/hbw/store_empty_bucket","/hbw/get_empty_bucket","/hbw/unload"]` (lower = higher); activities not in the list get lowest priority.
- **vgr FIFO:** plain `simpy.Resource` (FIFO by default).
- **Service-time samplers:** `empirical_quantiles` via `np.interp(rng.uniform(), quantile_probs, quantiles)` (inverse-CDF); `triang` via `scipy.stats.triang(c, loc, scale)`; `constant` fixed; `categorical` via `rng.choice` — all as-is per spec.
- **VGR role-based assignment:** per-step `resources` map pins `vgr_2` for the first `/vgr/pick_up_and_transport` and `vgr_1` for the rest (incl. WF_104/WF_108 documented exceptions).
- **Intra-case concurrency:** `case_process` runs a step as a background process when the next step is `concurrent_with_previous=true`, joined before the next non-concurrent step — so `/hbw/store_empty_bucket` genuinely overlaps `/ov/burn` / `/vgr/pick_up_and_transport`.
- **Failures:** per-activity `failure_probability` gated by `FAILURES_ENABLED`; a failed attempt logs a `failure` row and the activity is retried (up to `MAX_ATTEMPTS=20`); `FAILURES_ENABLED=False` forces `p_fail=0`. (Missing: the 26.53 s `retry_delay`.)
- **No trace replay:** case ids generated as `case_1..case_N`; no observed ids/timestamps; no file I/O.
- **Knobs read at call time:** `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`, `SIMULATION_TIME`, `RESOURCE_CAPACITIES` all read inside `run_single_replication`.

---

## 6. Spec deviations vs discovery evidence (`check_spec_against_evidence`)

All flagged deviations are the **early-exit** items: for each of the 9 variants, spec `early_exit_probability = 0.00` vs observed 0.50–1.00 (cases stopping mid-process inside the window), plus "no early exits in the spec, but 12 of 18 cases end inside the window without the terminal activity."

**These are documented modelling decisions, NOT implementation errors.** Per binding constraint 10 (authoritative context), the end-of-process warehouse-return tail (`hbw_1/get_empty_bucket → vgr → hbw_1/store`) is canonical for every variant and any absence is **time-window truncation, not optionality**. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only. The spec's `assumptions` section records each of these as an `[evidence override, source=context_file]` decision with full justification. Therefore the model correctly sets `early_exit_probability = 0.0` and runs every case to `/hbw/store`; the observed mid-window stops are truncation. **No spec change is warranted for these.**

---

## 7. Remaining discrepancies and their likely cause

| Discrepancy | Likely cause | Actionable? |
|---|---|---|
| `completed_cases` +300% (12 vs 3) | **A** — two-phase arrival model not honoured (compiler gap) | Requires compiler fix (two-phase branch) |
| `release_spacing_median_s` 71.5 vs 2.0 s | **A** — no fixed 8-case initial burst | Requires compiler fix |
| arrival EMD 454.6 s | **A** — generic burst path instead of two-phase | Requires compiler fix |
| `variant JSD` 0.097 | **A** — per-case uniform sampling instead of exactly-2-per-variant | Requires compiler fix |
| hbw waiting 38.5 vs 289 s | **A** (release-timing effect) + extraneous hand-off delay | Improves with A; residual is a release-timing model choice |
| vgr waiting 62.4 vs 26.4 s | **A** — over-generation increases contention | Improves with A |
| `flow_time_completed_s` +18.6% | **B** (missing retry_delay) + **A** | Improves with A + B |
| `overlapping_steps_per_case` −22.4% | **B** + **A** | Improves with A + B |
| MR3 metamorphic FAIL | **B** — retry_delay not applied | Requires compiler fix |

**None of the remaining discrepancies are spec errors or model-logic errors fixable within compiler mode.** Both root causes (A, B) are **compiler gaps**: the spec already contains the correct structures (`primary_model = two_phase_binding` with full two-phase fields; `retry_delay = 26.53` on all three failure-capable activities), but the compiler (a) dispatches on the top-level `arrivals.model` enum and has no two-phase code path, and (b) never reads `retry_delay`. The coding agent can only recompile from the spec and has no tool to hand-edit `simulation.py` or the compiler, so a recompile reproduces both bugs.

---

## 8. Recommended change requests (for the compiler owner / spec owner)

1. **Arrivals (highest impact):** make the compiler dispatch on `arrivals.primary_model` (or set top-level `model` to `two_phase_binding`) so the two-phase structure is used: 8 cases at `Uniform[0, 6.905798]` s (÷ `ARRIVAL_RATE_SCALE`), then 10 cases with IATs resampled (with replacement) from the 9 empirical values `[1751.328, 2.359, 0.812, 138.298, 0.687, 93.406, 5.531, 2.0, 280.906]` (÷ `ARRIVAL_RATE_SCALE`); assign variants as exactly 2 per variant (18 total, shuffled). This is the single highest-impact fix (drives `completed_cases`, `release_spacing`, arrival EMD, `cases_entered`, `variant JSD`, and most waiting/utilisation deviations).
2. **Failures:** apply `retry_delay` (26.53 s) between a failed attempt and its retry in `do_step` (read from `activities[*].retry_delay`). This flips MR3 to pass and corrects flow-time/retry timing.
3. **(Optional, after 1–2):** re-run the behavioural check; if hbw waiting (289 s) still lags, revisit the extraneous hand-off/transport/release delay model — but this is expected to improve substantially once arrivals match.

---

## 9. Verdict summary

**FAIL.** The model is contract-clean (25/25) and structurally correct (resources, queue disciplines, service-time samplers, VGR role assignment, intra-case concurrency, failure gating, no trace replay), but it does not reproduce the observed arrival structure because the compiler does not implement the binding two-phase arrival model (it uses the demoted generic `two_regime_bursts` path) and does not apply the 26.53 s `retry_delay`. This drives `completed_cases` +300% (behavioural FAIL) and the MR3 metamorphic failure. Both root causes are **compiler gaps** — the spec is correct and already contains the required structures — and cannot be resolved by the coding agent within compiler mode (it can only recompile, which reproduces the bugs). Resolving them requires a compiler change (two-phase arrival branch + `retry_delay` application), after which the model is expected to pass.
