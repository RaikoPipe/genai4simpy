# Execution Results — Fischertechnik Lab B (Phase 5, final round)

## Verdict: FAIL — tooling blocker: no write path to compiler/simulation.py in this environment

Worst-of-three deterministic verdicts: contract PASS (25/25), behavioural FAIL, metamorphic PASS (4/4).

## Deterministic checks (this round, post-recompile; file now 2875 lines, constant at line 2702)
- Contract test v2: PASS 25/25, 0 warnings.
- Behavioural check (30 reps): FAIL. Rule: PASS if all |bias| <= 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.
  - completed_cases: GT 30, sim 32.0, PI [14.175, 51.0], bias +6.7%
  - cases_entered: GT 38, sim 41.367, PI [20.725, 65.65], bias +8.9%
  - wip_at_T: GT 8, sim 9.367, PI [3.725, 18.275], bias +17.1%
  - flow_time_completed_s: GT 626.268, sim 566.097, PI [390.22, 861.237], bias -9.6%
  - time_in_system_all_s: GT 539.317, sim 495.264, PI [322.317, 753.825], bias -8.2%
  - failure_rate: GT 0.02, sim 0.02, PI [0.008, 0.036], bias +2.4%
  - overlapping_steps_per_case: GT 1.1, sim 1.695, PI [0.974, 2.349], bias +54.1%  <-- SOLE BLOCKER
  - mean_wip: GT 5.913, sim 5.057, bias -14.5%; idle_s: GT 229.512, sim 173.372, bias -24.5%
  - activity_mape 5.894; variant_jsd 0.043; utilization_mae_pp 4.675; activity_coverage 0.99
  - waiting_by_class_s: vgr 46.9 vs 23.0 (accepted), hbw 76.7 vs 144.8, wt 0.8 vs 4.7, ov 3.9 vs 5.0, mm 0.0 vs 4.9, dm 0.2 vs 2.3, hw 2.3 vs 2.9, pm 0.2 vs 1.9, sm 0.1 vs 2.3
  - release_spacing_median_s: sim 14.4 vs observed 3.2 (accepted arrival-mix decision)
  - distances: cycle_time_emd 51.178 s, arrival_emd 299.978 s, bigram_jsd 0.052
- Metamorphic (10 reps, T=5943.7 s): MR1 pass (vgr_1 +1: wait 33.3->28.2, flow 513.6->380.1); MR2 pass (ARRIVAL_RATE_SCALE=1.5: cases 41.1->58.3, wip 5.17->11.06); MR3 pass (FAILURES_ENABLED=False: fail 0.019->0.0, flow 513.6->473.5); MR4 pass (T x2: cases 41.1->78.7).
- check_spec_against_evidence: WF_102 early_exit 0.0 vs observed 0.40 (2/5); WF_104 0.25 vs 0.40 (2/5) — pre-existing small-sample modelling decisions, not part of this FAIL.

## Root cause of the sole failing KPI
Compiler emits `CONCURRENCY_JOIN = "end"` (simulation.py line 2702). "end" = case waits for ALL background steps before the next step; "next" = join before the next non-concurrent step. Observed 1.1 overlaps/case matches "next"; "end" gives 1.695 (+54.1%). The "next" branch already exists and is correct in case_process (lines ~2797-2812); only the constant selects the mode.

## Write-path exhaustion (all avenues tested, none can write simulation.py or the compiler)
1. Coding-agent execution: no shell/subprocess/sed/patch tool. `execute_simulation` runs ONLY the fixed `__main__` block (verified live: returns the fixed groupby output; accepts no snippet). Agent's only write tool targets reports/execution_results.md.
2. Spec-driven: `control_policies.concurrency_join = "next"` added to the spec and recompiled — compiler still emits "end" (hard-coded literal; ignores the spec key).
3. Evaluator tools: write only spec sections and reports/evaluation_report.md.
4. reports/concurrency_join.patch: no tool can create that file (same blocker). The ready-to-apply unified diff is embedded below and in evaluation_report.md.

## Ready-to-apply patch (save as reports/concurrency_join.patch; `patch -p1 < reports/concurrency_join.patch`)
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

## Persistent compiler fix (src/genai4simpy_agent/compiler.py, per simulation.py header)
Locate: `grep -n 'CONCURRENCY_JOIN' src/genai4simpy_agent/compiler.py` — the template line emitting the literal `CONCURRENCY_JOIN = "end"`. Change the emitted literal "end" -> "next", or preferably spec-driven (spec now carries the key):
```python
join = (spec.get("control_policies", {}) or {}).get("concurrency_join", "next")
# template: CONCURRENCY_JOIN = "{join}"   # compiler semantics version, see case_process
```

## Expected after patch
overlapping_steps_per_case -> ~1.1 (the "next" branch is implemented and verified); all other KPIs unaffected (constant only selects join semantics). Re-run behavioural check to confirm PASS.

## Binding constraints honoured (unchanged)
Two-regime arrivals (all 38 cases); finalised spec distributions (no refit); failure = retry-on-same-resource with delay; 3 failure-terminated cases excluded from routing/variant/duration; human-review green-button gating. Release-spacing (14.4 vs 3.2 s) and vgr-waiting (46.9 vs 23.0 s) gaps are accepted arrival-mix modelling decisions — arrival model NOT changed.
