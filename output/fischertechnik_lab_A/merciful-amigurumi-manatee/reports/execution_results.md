# Execution Results — fischertechnik_lab_A / merciful-amigurumi-manatee

## Action taken
Recompiled `simulation.py` from the simulation spec (2270 lines, deterministic compiler).
**No spec parameters were altered** — the spec is unchanged and is the single source of truth.
The recompile reproduced the reported bug verbatim: the defect is in the compiler's
`do_step`/`case_process` code generation, so recompiling from the (correct) spec cannot fix it.
A compiler patch is required (see "Required fix" below).

## Root cause (confirmed in freshly compiled code)
- `do_step` (lines 2154–2174): after logging the attempt,
  `if not failed: return True` / `if act.get("on_failure", "retry") != "retry": return False`.
  Since every spec activity has `on_failure: "none"`, a failed attempt returns `False`.
- `case_process` (lines 2176–2207): `ok = yield env.process(do_step(case, step))` followed by
  `if not ok: return` — the case **terminates on any failure** instead of proceeding to the
  next step.
- This contradicts the spec `assumptions` (authoritative): on failure the case proceeds to its
  next step or terminates via early-exit logic; no automatic retry loop; failed attempts are
  logged once with `lifecycle:state = "failure"`.

## Verification results (on the recompiled, still-buggy build)

### Contract test — PASS (26/26 checks)
- Importable without side effects; `run_single_replication(1)` twice and `(2)` reproducible per seed.
- All required columns present incl. `case_arrival`, `queue_enter`; numeric times;
  `operation_end_time >= time:timestamp >= queue_enter`; resources ⊆ `RESOURCE_CAPACITIES`;
  activity/variant vocabulary matches spec; no hard-coded observed case ids; no file I/O;
  knobs (`SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) read at call time.
- Warnings only: `/pm/punch_recesses`, `/pm/punch_ribbing` not emitted in seed 1 (rare branches).

### Behavioural check (30 replications vs observed log) — FAIL
| KPI | sim mean | observed | bias |
|---|---|---|---|
| completed_cases | 0.567 | 3 | **−81.1%** |
| cases_entered | 21.83 | 18 | +21.3% |
| wip_at_T | 21.27 | 15 | +41.8% |
| flow_time_completed_s | 453.9 | 656.4 | −30.9% |
| time_in_system_all_s | 220.6 | 660.5 | **−66.6%** |
| failure_rate | 0.120 | 0.0417 | **+187.3%** |
| overlapping_steps_per_case | 1.893 | 1.667 | +13.6% |
| mean_wip | 2.268 | 7.09 | **−68.0%** |
| idle_s | 45.1 | 261.1 | −82.7% |
| activity duration MAPE | 28.1% | — | (worst /sm/sort 34%) |
| variant JSD | 0.114 | — | > 0.05 |
| hbw mean waiting | 55.8 s | 289 s | — |

Interpretation: 21.8 cases enter but only 0.57 complete and WIP at T is 21.3 — nearly every
case is aborted mid-routing by the failure-terminates-case bug. The inflated failure rate
(+187%) is a symptom: aborted cases stop generating later (mostly successful) steps, so the
attempt mix skews toward the high-failure-probability early steps.

### Metamorphic tests (10 replications) — 2 FAIL
- **MR1 FAIL**: +1 capacity at hbw_2 → wait 18.0→11.9 s (good) but flow 221.9→277.2 s (increased).
- **MR2 PASS**: ARRIVAL_RATE_SCALE=1.5 → cases 22.9→33.6, WIP 2.43→4.36.
- **MR3 FAIL**: FAILURES_ENABLED=False → failure rate 0.123→0.0 (good) but flow 221.9→397.9 s
  (increased — disabling failures should only let more cases run to completion).
- **MR4 PASS**: SIMULATION_TIME×2 → cases 22.9→43.8.

MR1/MR3 failures are consistent with the broken case lifecycle (cases dying on failure distort
flow-time comparisons), not with the arrival or resource wiring.

## Required fix (compiler change request — spec is correct as-is)
In the compiler's `do_step`/`case_process` generation:
1. `do_step` must return "attempt executed, case continues" for BOTH outcomes (e.g. always
   `return True` after logging, or a status the caller interprets as continue). Keep exactly
   one log row per attempt with the correct `lifecycle:state`.
2. `case_process` must NOT `return` on a failed attempt; it must proceed to the next step of
   the variant routing (failed step skipped). No retry loop for `on_failure: "none"`.
3. Case termination only via: (a) existing early-exit logic
   (`early_exit_probability` / `early_exit_after_n_steps` / `early_exit_after`), or
   (b) reaching the end of the variant's step list (terminal `/hbw/store` for completing variants).
4. Keep everything else identical: seed handling, call-time knob reads, `RESOURCE_CAPACITIES`,
   event-log columns, two-regime bursty arrivals, hbw priority queue (spec `priority_order`),
   vgr FIFO, per-step fixed resources, early-exit logic, intra-case concurrency
   (`concurrent_with_previous`), no file I/O, no observed case ids, no state across calls.
5. Do NOT tune any spec parameter (durations, failure probabilities, variant probabilities,
   early-exit probabilities, arrival distributions) to hit KPIs — the Beta posterior-mean
   failure probabilities are intentionally above raw rates.

## Expected post-fix sanity (seed 1, 3183 s window)
- Completed cases (reached /hbw/store): small positive number (observed 3/18).
- Early exits dominate; WIP at T far below cases entered; failure rate ~4–12%.
- MR3: FAILURES_ENABLED=False → failure rate exactly 0, flow time not increased.
- MR1: +1 capacity at hbw_2 → mean waiting not increased.

## Status
BLOCKED on compiler patch. The spec is complete and correct; the remaining gap is a
compiler code-generation defect (failure handling), not a spec decision.
