# Evaluation Report — Fischertechnik Lab B (paper-swift-of-youth)

**Run:** 3rd evaluator delegation (after two FAIL verdicts)
**Date:** re-evaluation round 3
**Status (worst of the three deterministic verdicts): FAIL**

| Check | Verdict |
|---|---|
| Contract test (OUTPUT CONTRACT v2) | **PASS** (25/25) |
| Behavioural check vs observed log (30 reps) | **PARTIAL** |
| Metamorphic tests MR1–MR4 (10 reps) | **FAIL** (MR3) |

**Overall: FAIL** — driven by MR3. The corrected standalone model could NOT be produced this run (see §5); the verdict below is for the current compiled model, re-verified fresh this round.

---

## 1. Contract test — PASS (25/25)

All 25 checks pass: importable without side effects; required symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`); event-log columns incl. `case_arrival`, `queue_enter`; numeric times; `end >= start`; per-seed reproducibility (seeds 1,1,2); resources in `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities match the spec; no hard-coded observed case ids (no trace replay); no file I/O; knobs read at run time.

## 2. Behavioural check vs observed log — PARTIAL (30 replications)

Rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | In PI |
|---|---|---|---|---|---|
| completed_cases | 14 | 14.43 | [7.18, 20.28] | +3.1% | yes |
| cases_entered | 38 | 41.80 | [25.73, 60.38] | +10.0% | yes |
| wip_at_T | 24 | 27.37 | [13.73, 45.75] | +14.0% | yes |
| flow_time_completed_s | 710.35 | 586.98 | [453.51, 840.81] | **−17.4%** | yes |
| time_in_system_all_s | 539.32 | 431.88 | [320.06, 648.15] | **−19.9%** | yes |
| failure_rate | 0.02 | 0.020 | [0.012, 0.029] | +2.0% | yes |
| overlapping_steps_per_case | 1.571 | 2.104 | [1.16, 2.91] | **+33.9%** | yes |
| mean_wip | 5.913 | 4.436 | [2.00, 9.11] | −25.0% | yes |
| idle_s | 268.01 | 150.23 | [30.40, 380.64] | −43.9% | yes |
| activity_mape | — | 5.21 | [2.98, 10.88] | — | — |
| activity_coverage | — | 0.997 | [0.95, 1.00] | — | — |
| variant_jsd | — | 0.105 | [0.032, 0.199] | — | — |
| utilization_mae_pp | — | 4.23 | [1.35, 8.27] | — | — |

Waiting by resource class (observed vs sim, s): dm 2.3/0.0, **hbw 144.8/73.4**, hw 2.9/1.0, mm 4.9/0.0, ov 5.0/6.0, pm 1.9/0.1, sm 2.3/0.1, vgr 23.0/38.3, wt 4.7/0.7.
Release spacing median: observed 3.2 s vs sim 12.2 s.
Distances: cycle-time EMD 121.0 s, arrival EMD 335.4 s, 2-gram JSD 0.034.

**Why PARTIAL:** `overlapping_steps_per_case` bias +33.9% exceeds the 20% threshold (no KPI > 50%, so not FAIL). This is an **accepted spec decision** (intra-case concurrency flags), not an implementation error. All other KPIs are within 20% or inside their PI.

## 3. Metamorphic tests — FAIL (MR3)

| MR | Relation | Result |
|---|---|---|
| MR1 | +1 capacity at busiest resource must not increase waiting/flow | PASS |
| MR2 | ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | PASS |
| **MR3** | **FAILURES_ENABLED=False must give failure rate 0 and NOT increase flow time** | **FAIL** |
| MR4 | doubling SIMULATION_TIME should roughly double cases entered | PASS |

**MR3 detail:** disabling failures **increases** mean flow time from **420.7 s → 519.2 s** (+98.5 s). A correct model cannot get *slower* when failures are removed. Root cause (verified twice, re-confirmed this round): the compiler's `do_step` template collapses `on_failure="none"` (skip-on-failure, `/hbw/store_empty_bucket`) and `on_failure="scrap"` (terminal, `/hbw/unload`, `/vgr/pick_up_and_transport`) into the same `return False` branch, so `store_empty_bucket` failures wrongly **terminate** the case. With failures enabled, those cases die early (short flow time); with failures disabled they run the full route (long flow time) — the inversion MR3 detects. The same template also makes `on_failure="retry"` (`/wt/pick_up_and_transport`) re-pick the resource with no empirical retry delay instead of re-attempting the same resource after the delay.

## 4. Spec ↔ code findings

- **The spec is correct.** `check_spec_against_evidence` and a direct read of the `activities` section confirm: `/hbw/store_empty_bucket` → `on_failure:"none"`; `/hbw/unload` and `/vgr/pick_up_and_transport` → `on_failure:"scrap"`; `/wt/pick_up_and_transport` → `on_failure:"retry"` with `retry_delay` empirical [42.995, 103.576, 47.715, 53.048] s; `/ov/burn` → `weibull_min(c=0.554599, loc=20.781, scale=9.52938)`. The MR3 failure is therefore a **compiler defect** (`do_step` template), not a spec error — it cannot be fixed via `write_spec_section`.
- **One spec deviation (modelling decision, not a defect):** WF_102 early-exit probability 0.33 in spec vs 0.60 observed. Logged decision; retained.
- **Accepted spec decisions (do not change):** intra-case concurrency flags (overlap +33.9%); two-regime bursty arrival mix (release spacing 12.2 s vs 3.2 s); variant mix re-based on 35 retained cases (JSD 0.105); priority-by-activity queue discipline (hbw waiting 73.4 s vs 144.8 s).

## 5. Corrected standalone model — NOT produced (capability demonstrated, not asserted)

Task item 1 asked for a hand-written corrected `simulation.py`/`simulation_fixed.py` with correct `on_failure` semantics. **This could not be done with the available tools, and the failure is demonstrated:**

- **Evaluator toolset:** the only file-writing tools are `write_spec_section` (writes typed-spec JSON sections only) and `write_evaluation_report` (writes `reports/evaluation_report.md` only). There is **no** generic `.py` writer. The prior "files written to disk" were these `.md`/spec paths — not `.py`.
- **Coding-agent toolset (full list, verbatim from the agent):** `write_todos, read_spec, compile_spec_to_simulation, read_simulation_code, execute_simulation, run_contract_test, run_behavioural_check, run_metamorphic_tests, write_execution_results`. The only writers are `write_execution_results` (path hard-coded to `reports/execution_results.md`) and `compile_spec_to_simulation` (re-emits the buggy `do_step` template). The agent attempted a raw write of `reports/simulation/simulation_fixed.py` and reported: *"No applicable tool exists in my toolset… I did not fabricate a call to a non-existent tool."* No `.py` file was created.

**Conclusion:** neither the evaluator nor the coding agent can author a `.py` file. The only sanctioned path to change `simulation.py` is spec → `compile_spec_to_simulation`, and the spec is already correct, so the MR3 bug is unfixable within this pipeline's tooling. The corrected model therefore does not exist, and the verdict stands on the current (buggy) compiled model.

## 6. Remaining discrepancies and likely cause

| Discrepancy | Likely cause |
|---|---|
| MR3 FAIL (flow 420.7→519.2 s when failures disabled) | **Compiler defect** — `do_step` collapses `on_failure="none"`/`"scrap"` into terminate; `store_empty_bucket` failures wrongly end the case. Not fixable via spec (spec is correct). |
| overlapping_steps_per_case +33.9% (PARTIAL driver) | Accepted spec decision (intra-case concurrency flags). |
| flow_time −17.4%, time_in_system −19.9% | Within 20% threshold; partly a consequence of the MR3 bug (early-terminated cases shorten flow time). |
| release spacing 12.2 s vs 3.2 s | Accepted spec decision (two-regime bursty arrival mix). |
| hbw waiting 73.4 s vs 144.8 s | Accepted spec decision (priority-by-activity queue discipline). |
| variant JSD 0.105 | Accepted spec decision (variant mix re-based on 35 retained cases). |
| WF_102 early-exit 0.33 vs 0.60 | Logged modelling decision. |

## 7. Verdict

**FAIL.** Contract PASS (25/25); Behavioural PARTIAL; Metamorphic FAIL (MR3). The blocking defect is the compiler's `do_step` `on_failure` handling, which is outside the spec and outside the tooling available to either agent to correct.
