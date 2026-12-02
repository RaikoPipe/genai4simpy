# Execution Results — Fischertechnik Lab A (simulation.py)

Compiled deterministically from the typed simulation spec by the SimPy compiler
(`compile_spec_to_simulation`). File: `reports/simulation/simulation.py` (2506 lines).
Data source: `eventlog_cleaned.parquet` (18 cases, 9 variants, 15 resources, ~3183 s window).

## 1. Contract test — PASS (25/25)
`run_contract_test`: **passed**, 25 checks, 0 failed, 0 warnings.
- Importable without side effects; demo guarded by `if __name__ == "__main__"`.
- Required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES` (15 resources, all capacity 1), `SIMULATION_TIME` (3183.202249), `ARRIVAL_RATE_SCALE` (1.0), `FAILURES_ENABLED` (True).
- Event-log columns exact: `case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state`.
- Times numeric, `operation_end_time >= time:timestamp >= queue_enter`; reproducible per seed (1,1,2).
- Activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids, no file I/O, knobs read at call time.

## 2. Behavioural check — FAIL (30 replications)
Rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | observed | sim mean | 95% PI | bias % | in PI |
|---|---|---|---|---|---|
| completed_cases | 3 | 12.0 | [9, 15.55] | **+300.0** | no |
| cases_entered | 18 | 19.4 | [11.7, 28.6] | +7.8 | yes |
| wip_at_T | 15 | 7.4 | [0.7, 15.0] | −50.7 | yes |
| flow_time_completed_s | 656.4 | 778.3 | [540.6, 1416.8] | +18.6 | yes |
| time_in_system_all_s | 660.5 | 690.5 | [443.8, 1201.0] | +4.6 | yes |
| failure_rate | 0.042 | 0.041 | [0.011, 0.066] | −2.5 | yes |
| overlapping_steps_per_case | 1.667 | 1.293 | [0.62, 1.90] | −22.4 | yes |
| mean_wip | 7.09 | 5.23 | [1.9, 12.6] | −26.2 | yes |
| release_spacing_median_s | 2.0 | 71.5 | — | — | — |

Supporting: activity MAPE 11.2%, activity coverage 0.973, variant JSD 0.097, utilisation MAE 6.8 pp,
cycle-time EMD 194 s, arrival EMD 454.6 s, bigram JSD 0.056.
Waiting by class (obs vs sim, s): hbw 289 vs 38.5, vgr 26.4 vs 62.4, sm 2.7 vs 6.3, wt 5.5 vs 0.3, mm 6.2 vs 0.0, dm 4.1 vs 0.1, hw 3.9 vs 0.3, ov 6.2 vs 2.0, pm 3.2 vs 0.1.
Largest utilisation deviations (pp): vgr_1 20, hbw_1 17, sm_1 12.

**Verdict: FAIL** — driven by `completed_cases` (+300%, > 50% threshold).

## 3. Root causes (spec elements most likely responsible)

### A. `arrivals` — PRIMARY model not honoured (dominant cause)
The compiler's arrival generator keys off the **top-level** `arrivals.model` enum, which is
`"two_regime_bursts"` (kept only for schema compatibility). It therefore runs the **generic burst
path** (`burst_size` categorical + `intra_burst_iat` + `inter_burst_gap` triang) and **never reads**
`arrivals.primary_model` (`two_phase_binding`), `phase1_initial_burst`, or `phase2_steady_state`.

Consequences vs the binding two-phase structure:
- **No fixed 8-case initial burst** spread over [0, 6.905798] s. The generic path emits a random
  burst size (mean 2.57) with random intra-burst gaps, so the release pattern is wrong.
  → `release_spacing_median_s` sim 71.5 s vs observed 2.0 s; arrival EMD 454.6 s.
- **No fixed 10-case steady state** driven by the 9 empirical IATs
  `[1751.328, 2.359, 0.812, 138.298, 0.687, 93.406, 5.531, 2.0, 280.906]` (mean 252.8 s). The
  generic path instead keeps emitting bursts for the whole horizon (mean gap 377.5 s), so the
  total released count is unbounded by the 18-case workload.
  → `cases_entered` sim 19.4 (wide PI [11.7, 28.6]) vs 18; `completed_cases` sim 12 vs observed 3
    (the observed "3" is the count of cases that finished `/hbw/store` inside the window; the
    generic over-generation plus the missing early burst shifts which cases complete).
- **Variant mix** is sampled per-case from `vprob` (uniform 1/9) rather than the binding
  "exactly 2 cases per variant, 18 total" assignment → variant JSD 0.097 (> 0.05).

This is a **spec/decision** issue: the spec's `model_note` and `flags` explicitly state the primary
model is `two_phase_binding` and the generic `two_regime_bursts` is a *documented alternative only*,
but the top-level `model` enum (which the compiler dispatches on) still says `two_regime_bursts`.
The compiler implements the spec exactly; the spec's top-level enum and its `primary_model` field
disagree, and the compiler follows the enum.

### B. `activities[*].retry_delay` — not applied on retry
`do_step` (lines 2390–2410) retries a failed attempt **immediately** after logging the `failure`
row; it never applies the `retry_delay` (constant 26.53 s) before re-requesting the resource.
Binding constraint 5 requires: failed attempt → log `failure` row → wait `retry_delay` → retry the
same activity → log `success` row. The missing 26.53 s gap slightly under-states flow time and
distorts the failure-retry timing (secondary contributor to `flow_time_completed_s` +18.6% and
`overlapping_steps_per_case` −22.4%).

### C. `control_policies` / `arrivals` — waiting-time shape (secondary)
- **hbw waiting** sim 38.5 s vs observed 289 s: the observed hbw delay is dominated by
  extraneous hand-off/transport/release delay (spec assumption: "64% overall, driven by hbw mean
  289 s, p90 924 s"), which is a *release/arrival-timing* effect, not queueing. Fixing the arrival
  model (A) is the primary lever; the priority queue itself is implemented correctly.
- **vgr waiting** sim 62.4 s vs observed 26.4 s: over-generation (A) increases vgr contention.
- **overlapping_steps_per_case** sim 1.293 vs 1.667: the `concurrent_with_previous` overlap is
  implemented (background process joined before the next non-concurrent step), but the missing
  retry_delay (B) and the arrival pattern (A) reduce the realised overlap.

## 4. What the compiler implemented correctly (verified in code)
- **Resources**: 15 `simpy.Resource`/`PriorityResource`, all capacity 1, built inside
  `run_single_replication` from `RESOURCE_CAPACITIES`.
- **hbw priority queue**: `simpy.PriorityResource` with `priority_of(resource, activity)` mapping
  activity → index in `priority_order` `["/hbw/store","/hbw/store_empty_bucket","/hbw/get_empty_bucket","/hbw/unload"]`
  (lower index = higher priority); activities not in the list get lowest priority.
- **vgr FIFO**: plain `simpy.Resource` (FIFO by default).
- **Service-time samplers** (`make_sampler`): `empirical_quantiles` via `np.interp(rng.uniform(), quantile_probs, quantiles)`
  (inverse-CDF); `triang` via `scipy.stats.triang(c, loc, scale)`; `constant` fixed; `categorical` via `rng.choice`.
- **VGR role-based assignment**: per-step `resources` map pins `vgr_2` for the first
  `/vgr/pick_up_and_transport` and `vgr_1` for the rest (incl. WF_104/WF_108 documented exceptions);
  `pick_resource` honours the step's `resources` weights.
- **Intra-case concurrency**: `case_process` runs a step as a background process when the next step
  is `concurrent_with_previous=true`, and joins it before the next non-concurrent step (v2 "next"
  semantics) — so `/hbw/store_empty_bucket` genuinely overlaps `/ov/burn` / `/vgr/pick_up_and_transport`.
- **Failures**: per-activity `failure_probability` gated by `FAILURES_ENABLED`; a failed attempt logs
  a `failure` row and the activity is retried (up to `MAX_ATTEMPTS=20`); `FAILURES_ENABLED=False`
  forces `p_fail=0`. (Missing: the 26.53 s `retry_delay` — see B.)
- **No trace replay**: case ids generated as `case_1..case_N`; no observed ids/timestamps; no file I/O.
- **Knobs read at call time**: `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`, `SIMULATION_TIME`,
  `RESOURCE_CAPACITIES` all read inside `run_single_replication`.

## 5. Spec elements not fully mapped to code (and how handled)
| Spec element | Status | Handling |
|---|---|---|
| `arrivals.primary_model = two_phase_binding` (phase1 burst of 8 over [0,6.905798] s; phase2 10 cases from 9 empirical IATs) | **NOT honoured** | Compiler dispatches on top-level `model`=`two_regime_bursts` and uses the generic burst path. The two-phase fields are present in the embedded SPEC but never read. |
| `arrivals.variant_mix` "exactly 2 per variant, 18 total" | **Partially** | Variants sampled per-case from uniform 1/9 `vprob`; not the fixed 2-per-variant assignment. |
| `activities[*].retry_delay` (constant 26.53 s) | **NOT applied** | Retry is immediate; the 26.53 s gap is not inserted. |
| `arrivals.phase1_initial_burst.intra_burst_iat_observed_s` / `phase2_steady_state.interarrival.values_s` | **NOT read** | Only the generic `intra_burst_iat`/`inter_burst_gap` are used. |
| Sorting ejection position uniform {1,2,3} | Not sampled | Spec says it does not change routing; no code path samples it (no observable effect on KPIs). |
| `burn_workpiece_size` deterministic per variant | Not a duration modifier | Pooled `/ov/burn` distribution used as-is (per binding rule 9); size lookup present in SPEC but not applied to duration. |

## 6. Recommended change requests (for the spec owner)
1. **Arrivals**: make the compiler dispatch on `arrivals.primary_model` (or set top-level `model`
   to `two_phase_binding`) so the two-phase structure is used: 8 cases at `Uniform[0, 6.905798]` s
   (÷ `ARRIVAL_RATE_SCALE`), then 10 cases with IATs resampled (with replacement) from the 9
   empirical values (÷ `ARRIVAL_RATE_SCALE`); assign variants as exactly 2 per variant (18 total).
   This is the single highest-impact fix (drives completed_cases, release_spacing, arrival EMD,
   cases_entered, variant JSD, and most waiting/utilisation deviations).
2. **Failures**: apply `retry_delay` (26.53 s) between a failed attempt and its retry in `do_step`.
3. (Optional, after 1–2) Re-run behavioural check; if hbw waiting (289 s) still lags, revisit the
   extraneous hand-off delay model — but this is expected to improve substantially once arrivals match.
