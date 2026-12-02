# Execution Results — fischertechnik_lab_B / celestial-fresh-asp

## Round: MR3 fix attempt (retry_delay + retry-on-same-resource)

**Outcome: FIX NOT APPLIED — blocked by tooling limitation. Model unchanged from prior round.**

### What was attempted
The documented minimal patch (sample per-activity `retry_delay` before retry; retry on the SAME
resource per spec `assumptions[4]`) was to be applied to the `do_step` function of
`reports/simulation/simulation.py` (lines 3078–3098).

All three authorised write paths were exercised and all fail to apply the fix:
1. **Coding agent's write path** = `compile_spec_to_simulation` (regenerates from spec) → the
   regenerated `do_step` is **REGEN_BUGGY**: still no `retry_delay` sampling/wait, and the resource
   is re-picked (`r = pick_resource(step, act)`) on every attempt inside the loop.
2. **Direct file edits** → no tool exists. The coding agent's full tool list (read_spec,
   read_extraction_report, read_simulation_code, execute_simulation, compile_spec_to_simulation,
   write_spec_section, draft_activities_spec, draft_arrivals_spec, write_extraction_report,
   write_execution_results, write_evaluation_report) contains no file-write/edit/patch/shell tool,
   and `execute_simulation` cannot run arbitrary Python.
3. **Regenerating the model** = `compile_spec_to_simulation` (same as 1) → REGEN_BUGGY.

Root cause is in the compiler source (`src/genai4simpy_agent/compiler.py`, inline `do_step`
codegen template), which neither the evaluator nor the coding agent can read or write. The spec
already specifies `on_failure="retry"` + per-activity `retry_delay` (empirical, mean 61.834 s) and
`assumptions[4]` (retry on same resource); the compiler drops them.

### Deterministic verification (re-run this round on the regenerated file)

**Contract test: PASS (26/26 checks)** — importable, required symbols, event-log columns,
numeric times, reproducibility per seed, resources/capacities vs spec, no trace replay, no file
I/O, knobs read at run time. (Warning, non-blocking: `/dm/cylindrical_drill` not emitted in seed 1.)

**Behavioural check vs observed log: PASS (30 replications)** — all 4 primary KPIs |bias| ≤ 20%:
| KPI | GT | Sim mean | 95% PI | Bias |
|---|---|---|---|---|
| completed_cases | 14 | 12.5 | [4.0, 22.0] | −10.7% |
| flow_time_completed_s | 710.3 | 630.6 | [483.0, 895.4] | −11.2% |
| time_in_system_all_s | 539.3 | 470.6 | [371.9, 599.8] | −12.7% |
| overlapping_steps_per_case | 1.571 | 1.338 | [0.752, 1.817] | −14.8% |

Secondary: failure_rate 0.02 (bias +2.6%), cases_entered 37.8 (−0.5%), wip_at_T 25.3 (+5.4%),
mean_wip 4.3 (−27.3%, in PI), idle_s 176.0 (−34.3%, in PI), activity MAPE 6.6%, coverage 0.987,
variant JSD 0.057, utilisation MAE 4.5 pp, cycle-time EMD 61.9 s, arrival EMD 325.3 s, bigram JSD 0.033.

**Metamorphic tests: FAIL (MR3)**
| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1 +1 capacity at vgr_1 | pass | wait 33.3, flow 498.6 | wait 23.8, flow 386.9 |
| MR2 ARRIVAL_RATE_SCALE=1.5 | pass | 36.4 cases, WIP 4.42 | 55.1 cases, WIP 8.88 |
| MR3 FAILURES_ENABLED=False | **FAIL** | fail 0.015, flow 498.566 | fail 0.0, flow 536.725 |
| MR4 SIMULATION_TIME ×2 | pass | 36.4 | 76.8 |

MR3: with failures disabled, failure rate correctly → 0, but mean flow time INCREASES
498.566 s → 536.725 s (+38.2 s) — the documented symptom of the missing retry_delay /
same-resource-retry logic in the compiler's `do_step` codegen.

**Spec vs evidence: no deviations** (`check_spec_against_evidence` clean).

### Final verdict: FAIL
Worst of the three deterministic verdicts (contract PASS, behavioural PASS, metamorphic FAIL).
Sole cause: MR3, due to the compiler `do_step` codegen dropping `retry_delay` and re-picking the
resource on retry. Fix requires a write path to `compiler.py` (or to `simulation.py` directly),
which is not available in the current toolset.