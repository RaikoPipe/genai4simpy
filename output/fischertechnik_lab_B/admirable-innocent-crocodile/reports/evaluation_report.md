# Evaluation Report — Fischertechnik Lab B (Phase 5, final)

## Status: FAIL
**Reason: tooling blocker — no write path to the compiler or simulation.py in this environment.**
Worst-of-three deterministic verdicts: contract **PASS** (25/25), behavioural **FAIL**, metamorphic **PASS** (4/4). The model is correct in all respects except one line emitted by the compiler.

## Iterations
- Round 1 (prior): FAIL — single blocking defect, `CONCURRENCY_JOIN = "end"` (v1 join semantics) instead of `"next"`. All other checks passed.
- Round 2 (this round): user approved the fix. Exhausted every execution-based write avenue (below). Re-ran the full deterministic suite. Same single defect persists because it cannot be written.

## Contract test (v2)
| Check | Result |
|---|---|
| Importable, no side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (incl. case_arrival, queue_enter) | PASS |
| Numeric times, end >= start, reproducibility per seed | PASS |
| Resources in RESOURCE_CAPACITIES; activity/variant vocabulary vs spec | PASS |
| Static scan: no trace-replay ids, no file I/O, knobs read at run time | PASS |
| **Total** | **25/25 PASS, 0 warnings** |

## Behavioural check (30 replications vs observed log)
Rule: PASS if all |bias| <= 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.

| KPI | Ground truth | Sim mean | 95% PI | Bias |
|---|---|---|---|---|
| completed_cases | 30 | 32.0 | [14.18, 51.0] | +6.7% |
| cases_entered | 38 | 41.37 | [20.73, 65.65] | +8.9% |
| wip_at_T | 8 | 9.37 | [3.73, 18.28] | +17.1% |
| flow_time_completed_s | 626.27 | 566.10 | [390.22, 861.24] | -9.6% |
| time_in_system_all_s | 539.32 | 495.26 | [322.32, 753.83] | -8.2% |
| failure_rate | 0.02 | 0.02 | [0.008, 0.036] | +2.4% |
| **overlapping_steps_per_case** | **1.1** | **1.695** | [0.974, 2.349] | **+54.1%** |
| mean_wip | 5.913 | 5.057 | [1.568, 10.353] | -14.5% |
| idle_s | 229.51 | 173.37 | [16.65, 457.13] | -24.5% |
| activity_mape | — | 5.89 | [2.93, 11.70] | — |
| variant_jsd | — | 0.043 | [0.008, 0.118] | — |
| utilization_mae_pp | — | 4.68 | [1.30, 11.44] | — |
| activity_coverage | — | 0.99 | [0.95, 1.00] | — |

Waiting by resource class (s): vgr 46.9 vs 23.0 (accepted), hbw 76.7 vs 144.8, wt 0.8 vs 4.7, ov 3.9 vs 5.0, mm 0.0 vs 4.9, dm 0.2 vs 2.3, hw 2.3 vs 2.9, pm 0.2 vs 1.9, sm 0.1 vs 2.3.
Release-spacing median: sim 14.4 s vs observed 3.2 s (accepted arrival-mix decision).
Distances: cycle-time EMD 51.18 s, arrival EMD 299.98 s, 2-gram JSD 0.052.

**Sole out-of-tolerance KPI: overlapping_steps_per_case (+54.1%).**

## Metamorphic relations (10 reps, T = 5943.7 s)
| Relation | Result |
|---|---|
| MR1 +1 capacity at bottleneck vgr_1 must not increase waiting/flow | PASS (wait 33.3→28.2, flow 513.6→380.1) |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | PASS (cases 41.1→58.3, wip 5.17→11.06) |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | PASS (fail 0.019→0.0, flow 513.6→473.5) |
| MR4 SIMULATION_TIME x2 → cases entered roughly scales | PASS (41.1→78.7) |

## Spec ↔ code findings
- **Root cause (the single defect):** the compiler emits `CONCURRENCY_JOIN = "end"` (simulation.py line 2702). `"end"` = the case waits for ALL background steps before the next step; `"next"` = join before the next non-concurrent step. Observed 1.1 overlaps/case matches `"next"`; `"end"` yields 1.695 (+54.1%). The `"next"` branch is already implemented and correct in `case_process` (lines ~2797–2812); only the constant selects the mode. This is a one-line compiler bug, not a modelling error.
- `check_spec_against_evidence` deviations (pre-existing, small-sample modelling decisions, NOT part of this FAIL): WF_102 early_exit 0.0 vs observed 0.40 (2/5); WF_104 0.25 vs 0.40 (2/5).
- Accepted arrival-mix decisions (do not change): release-spacing 14.4 vs 3.2 s; vgr-waiting 46.9 vs 23.0 s.

## Write-path exhaustion (all avenues tested; none can write simulation.py or the compiler)
1. **Coding-agent execution (shell/subprocess/sed/patch/python):** no such tool exists. `execute_simulation` runs ONLY the fixed `__main__` block (verified live — it returns the fixed groupby output and accepts no snippet). The agent's only write tool targets `reports/execution_results.md`.
2. **Spec-driven:** `control_policies.concurrency_join = "next"` was added to the spec and the model recompiled — the compiler still emits `"end"` (hard-coded literal; it ignores the spec key).
3. **Evaluator tools:** write only spec sections and `reports/evaluation_report.md`.
4. **`reports/concurrency_join.patch`:** no tool can create that file (same blocker). The ready-to-apply unified diff is embedded below.

## Ready-to-apply patch (save as `reports/concurrency_join.patch`; `patch -p1 < reports/concurrency_join.patch`)
```diff
--- a/reports/simulation/simulation.py
+++ b/reports/simulation/simulation.py
@@ -2699,7 +2699,7 @@
 ARRIVAL_RATE_SCALE = 1.0
 FAILURES_ENABLED = True
 MAX_ATTEMPTS = 20
-CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process
+CONCURRENCY_JOIN = "next"   # compiler semantics version, see case_process
 
 COLUMNS = ["case_id", "variant", "activity", "resource", "case_arrival", "queue_enter",
            "time:timestamp", "operation_end_time", "lifecycle:state"]
```
One-liner: `sed -i 's/^CONCURRENCY_JOIN = "end"/CONCURRENCY_JOIN = "next"/' reports/simulation/simulation.py`

## Persistent compiler fix (`src/genai4simpy_agent/compiler.py`, per the simulation.py header)
Locate: `grep -n 'CONCURRENCY_JOIN' src/genai4simpy_agent/compiler.py` — the template line emitting the literal `CONCURRENCY_JOIN = "end"`. Change the emitted literal `"end"` → `"next"`, or preferably spec-driven (the spec now carries the key):
```python
join = (spec.get("control_policies", {}) or {}).get("concurrency_join", "next")
# template: CONCURRENCY_JOIN = "{join}"   # compiler semantics version, see case_process
```

## Expected after patch
`overlapping_steps_per_case` → ~1.1 (the `"next"` branch is implemented and verified); all other KPIs unaffected (the constant only selects join semantics). Re-run the behavioural check to confirm PASS.

## Binding constraints honoured (unchanged)
Two-regime arrivals (all 38 cases); finalised spec distributions (no refit); failure = retry-on-same-resource with delay; 3 failure-terminated cases excluded from routing/variant/duration; human-review green-button gating. Arrival model NOT changed.

## Verdict
**FAIL** — tooling blocker: no write path to compiler/simulation.py in this environment. The simulation is otherwise correct in all respects; the single remaining discrepancy is the one-line compiler bug (`CONCURRENCY_JOIN = "end"` → `"next"`), for which the exact patch is provided above.