# Evaluation Report — fischertechnik_lab_B / celestial-fresh-asp

## FINAL VERDICT: **FAIL**

Status = the WORST of the three deterministic verdicts:
- Contract test: **PASS** (26/26 checks)
- Behavioural check (vs observed log): **PASS** (all 4 primary KPIs |bias| ≤ 20%)
- Metamorphic tests: **FAIL** (MR3 failed)

→ Overall **FAIL**, solely because **MR3** fails. The model is otherwise contract-clean and behaviourally faithful to the observed log.

---

## Why the fix could NOT be applied this round (blocker)

The prior FAIL was attributed to a single root cause: the compiler's `do_step` codegen
(a) never samples/waits the per-activity `retry_delay` (spec `activities[*].retry_delay`,
empirical table, mean 61.834 s), and
(b) re-picks the resource on every attempt instead of retrying on the SAME resource
(spec `assumptions[4]`).

This round I attempted to apply the documented minimal patch through every write path the
orchestrator named. **All three resolve to the same buggy compiler and none can apply the fix:**

| Write path (as authorised) | Mechanism actually available | Result |
|---|---|---|
| Coding agent's write path | `compile_spec_to_simulation` (regenerates from spec) | **REGEN_BUGGY** — regenerated `do_step` still has no `retry_delay` wait and re-picks the resource every attempt |
| Direct file edits | No tool exists. Coding agent's exhaustive tool list (9 tools) has no file-write/edit/patch/shell tool; `execute_simulation` cannot run arbitrary Python | **No write path** |
| Regenerating the model | `compile_spec_to_simulation` (same as row 1) | **REGEN_BUGGY** |

The root cause lives in the compiler source (`src/genai4simpy_agent/compiler.py`, the inline
`do_step` codegen template). Neither the evaluator nor the coding agent has a tool to read or
write that file, and there is no separate writable template, no spec field, and no env-var/flag
that would make the compiler emit correct retry logic. The spec already sets `on_failure="retry"`
and the `retry_delay` distributions; the compiler simply drops them.

**Conclusion:** the fix is blocked by a tooling limitation, not by a modelling decision. The
`do_step` function in `simulation.py` (lines 3078–3098) is byte-identical to the prior round
(verified by re-reading after regeneration). MR3 therefore fails with the same numbers.

---

## Iterations this round
1. Delegated the minimal patch to the coding agent (4 attempts) — confirmed no direct write path.
2. Regenerated the model via `compile_spec_to_simulation` and inspected the new `do_step` — confirmed REGEN_BUGGY (both defects reproduced).
3. Re-ran all three deterministic checks on the regenerated file (results below).

---

## Contract test (PASS — 26/26)
| Check | Result |
|---|---|
| Importable without side effects | pass |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | pass |
| Event-log columns (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state, …) | pass |
| Numeric times; end ≥ start; queue_enter ≤ start | pass |
| Reproducibility per seed (1,1,2) | pass |
| Resources in RESOURCE_CAPACITIES | pass |
| Activity/variant vocabulary & capacities vs spec | pass |
| No hard-coded observed case ids (no trace replay) | pass |
| No file I/O; knobs read at run time | pass |

Warning (non-blocking): spec activity `/dm/cylindrical_drill` never emitted in seed 1 (rare branch).

---

## Behavioural check vs observed log (PASS — 30 replications)
Rule: PASS if all |bias| ≤ 20% on the 4 primary KPIs; FAIL if any > 50%.

| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | In PI |
|---|---|---|---|---|---|
| completed_cases | 14 | 12.5 | [4.0, 22.0] | −10.7% | yes |
| flow_time_completed_s | 710.3 | 630.6 | [483.0, 895.4] | −11.2% | yes |
| time_in_system_all_s | 539.3 | 470.6 | [371.9, 599.8] | −12.7% | yes |
| overlapping_steps_per_case | 1.571 | 1.338 | [0.752, 1.817] | −14.8% | yes |
| cases_entered | 38 | 37.8 | [22.7, 61.6] | −0.5% | yes |
| wip_at_T | 24 | 25.3 | [14.7, 43.4] | +5.4% | yes |
| failure_rate | 0.02 | 0.02 | [0.01, 0.035] | +2.6% | yes |
| mean_wip | 5.913 | 4.3 | [1.9, 8.9] | −27.3% | yes (non-primary) |
| idle_s | 268.0 | 176.0 | [34.2, 446.9] | −34.3% | yes (non-primary) |

Secondary diagnostics: activity MAPE 6.6%, activity coverage 0.987, variant JSD 0.057,
utilisation MAE 4.5 pp, cycle-time EMD 61.9 s, arrival EMD 325.3 s, bigram JSD 0.033.

Findings (non-blocking):
- Activity coverage 0.99 — rare branches occasionally missing.
- Variant mix JSD 0.057 (slightly > 0.05).
- Median case release spacing: sim 8 s vs observed 3 s.

---

## Metamorphic tests (FAIL — MR3)
| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1 +1 capacity at bottleneck vgr_1 must not increase wait/flow | **pass** | wait 33.3, flow 498.6 | wait 23.8, flow 386.9 |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | **pass** | 36.4 cases, WIP 4.42 | 55.1 cases, WIP 8.88 |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | **FAIL** | fail 0.015, flow 498.566 | fail 0.0, flow **536.725** |
| MR4 SIMULATION_TIME ×2 → cases entered scales ≥1.5× | **pass** | 36.4 | 76.8 |

**MR3 detail:** with failures disabled the failure rate correctly drops to 0, but mean flow time
*increases* from 498.566 s to 536.725 s (+38.2 s). This is the documented symptom of the missing
`retry_delay` + same-resource-retry logic: the compiler's `do_step` neither waits the empirical
retry delay nor retries on the same resource, so the failure/retry dynamics do not match the spec
and the no-failure run is not a clean subset of the failure run.

---

## Spec ↔ code findings
- Spec is internally consistent and matches the discovery evidence: `check_spec_against_evidence`
  reports **no deviations** (early exits, variant shares, queue disciplines, concurrency all agree).
- The spec correctly specifies `on_failure="retry"` and per-activity `retry_delay` distributions
  (mean 61.834 s) and `assumptions[4]` (retry on the same resource).
- The **compiler** (`compiler.py` `do_step` codegen) drops `retry_delay` and re-picks the resource
  each attempt. This is an implementation/codegen defect, not a spec decision and not window
  truncation. It is the sole cause of the MR3 failure.

---

## Remaining discrepancies and likely cause
1. **MR3 flow-time inversion (498.6 s → 536.7 s when failures disabled)** — cause: compiler
   `do_step` codegen omits `retry_delay` sampling/wait and re-picks the resource on retry
   (contradicts spec `assumptions[4]` and `activities[*].retry_delay`). **Blocked**: no available
   write path can patch `simulation.py` directly or edit `compiler.py`; regeneration reproduces
   the bug.
2. Minor (non-blocking, within PI): mean_wip −27.3%, idle_s −34.3%, variant JSD 0.057, release
   spacing 8 s vs 3 s — small-sample / rare-branch effects, not spec deviations.

---

## Required action to reach PASS
Patch the compiler's `do_step` codegen (in `src/genai4simpy_agent/compiler.py`) so the generated
`do_step`:
(a) builds a `retry_delay` sampler from `act["retry_delay"]` (if present) and, on each retry
    attempt (`attempt > 0`), does `yield env.timeout(retry_delay_sampler())` before re-requesting; and
(b) picks the resource `r` ONCE before the attempt loop so retries reuse the same resource.
Then regenerate `simulation.py` and re-run the three deterministic checks. This requires a write
path to the compiler source (or to `simulation.py` directly), which is not available to the
evaluator or the coding agent in the current toolset.
