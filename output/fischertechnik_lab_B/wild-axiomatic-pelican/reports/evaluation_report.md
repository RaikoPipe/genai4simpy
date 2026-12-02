# Evaluation Report — fischertechnik_lab_B / wild-axiomatic-pelican

## Status: PARTIAL

Worst of the three deterministic verdicts:
- Contract test: **PASS** (25/25 checks)
- Behavioural check: **PARTIAL** (1 of 4 headline KPIs outside 20% tolerance)
- Metamorphic tests: **PASS** (4/4 relations)

Overall = **PARTIAL**.

## Phase 5 CONCURRENCY_JOIN fix — BLOCKED (cannot be applied from this toolset)

The requested in-place patch (`CONCURRENCY_JOIN = "end"` → `"next"` at line 2759 of `reports/simulation/simulation.py`) **could not be applied**. Neither the evaluator nor the coding agent has a file-write tool for `simulation.py`. The only code-writing path available to the coding agent is `compile_spec_to_simulation`, which **regenerates** the file from the spec and **re-emits** the hardcoded `CONCURRENCY_JOIN = "end"` — so re-compiling would overwrite any patch and is not a viable fix path. The durable fix is a one-line change in `src/genai4simpy_agent/compiler.py`, which is outside both toolsets (see "Known compiler defect" below).

Because the patch could not be applied, the model was re-verified in its **current (unpatched)** state. The numbers below are the final, verified numbers for the current code.

## Contract test (PASS, 25/25)
| Check | Result |
|---|---|
| Importable without side effects | PASS |
| Required symbols (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | PASS |
| Event-log columns (incl. case_arrival, queue_enter) | PASS |
| Numeric times, end >= start | PASS |
| Reproducibility per seed (1,1,2) | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary + capacities vs spec | PASS |
| No hard-coded observed case ids / file I/O / knobs not read at run time | PASS |

## Behavioural KPIs vs observed log (30 replications) — PARTIAL
| KPI | Observed (GT) | Sim mean | 95% PI | Bias % | Within 20%? |
|---|---|---|---|---|---|
| completed_cases | 14 | 15.87 | [9.73, 25.28] | +13.3 | ✅ |
| flow_time_completed_s | 710.35 | 665.60 | [458.66, 1055.87] | −6.3 | ✅ |
| time_in_system_all_s | 539.32 | 491.74 | [352.94, 790.35] | −8.8 | ✅ |
| **overlapping_steps_per_case** | **1.571** | **2.002** | [1.097, 2.748] | **+27.4** | ❌ |
| failure_rate | 0.020 | 0.017 | [0.007, 0.026] | −10.7 | ✅ |
| cases_entered | 38 | 44.17 | [32.45, 64.38] | +16.2 | ✅ |
| wip_at_T | 24 | 28.30 | [20.73, 43.93] | +17.9 | ✅ |
| mean_wip | 5.913 | 5.378 | [2.386, 10.811] | −9.0 | ✅ |

Supporting: activity MAPE 6.6%, activity coverage 0.983, variant JSD 0.039, utilisation MAE 4.6 pp.

The **only** KPI outside the 20% tolerance is `overlapping_steps_per_case` (bias +27.4%), which is exactly the signature of the `CONCURRENCY_JOIN = "end"` defect. All other headline KPIs are within tolerance.

## Metamorphic tests (PASS, 4/4)
| Relation | Status |
|---|---|
| MR1 +1 capacity at bottleneck vgr_1 must not increase waiting/flow | PASS (wait 29.7→28.9, flow 463.5→376.3) |
| MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered / mean WIP | PASS (40.4→48.9, WIP 4.78→7.19) |
| MR3 FAILURES_ENABLED=False → failure rate 0, flow not increased | PASS (0.019→0.0, flow 463.5→458.7) |
| MR4 SIMULATION_TIME ×2 → cases entered roughly scales | PASS (40.4→82.4) |

## Spec ↔ code findings
- The runtime join logic in `case_process` (line 2857) **already implements both** `"next"` and `"end"` semantics and branches on `CONCURRENCY_JOIN`. The spec's `control_policies.concurrency_join = "next"` is present in the embedded `SPEC` dict. So the **only** defect is the hardcoded constant `CONCURRENCY_JOIN = "end"` at line 2759.
- With `"end"`, the first clause of the join condition is always False, so backgrounded steps are joined only at `i == len(steps)-1`, letting a backgrounded predecessor overlap the flagged step **plus every subsequent step** it is still running during → inflates `overlapping_steps_per_case` to 2.002 (observed 1.571; spec-implied band ≈1.29–1.76).
- All other spec ↔ code mappings verified correct: priority queue on hbw (case_age), FIFO on vgr, per-resource vgr quantile tables, two_regime_bursts arrivals with initial burst at t0, raw point-estimate failure probabilities, retry/abandonment (0.4286), early exits.

## Known compiler defect (documentation only — NOT fixed here)
- **Location:** `src/genai4simpy_agent/compiler.py`, the generic-engine template line that emits `CONCURRENCY_JOIN = "end"`.
- **Durable fix (one line):** emit `CONCURRENCY_JOIN = "next"`, or better, emit `CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "next")` so the join mode is spec-driven.
- **Why it matters:** the spec (`control_policies.concurrency_join = "next"`, and `assumptions` Phase 5 CHANGE 2) mandates `"next"`. Every future re-compilation will re-introduce the bug until the compiler template is changed.
- **Expected effect once fixed:** `overlapping_steps_per_case` should drop from 2.002 toward the observed 1.571 / spec-implied ~1.76 (clearly below 2.002); `completed_cases` and `flow_time_completed_s` should be roughly unchanged (the fix only shortens background-step lifetimes; it does not change service times, arrivals, or routing).
- This is a code-faithfulness fix, not a KPI-tuning change. I did **not** attempt to edit compiler.py (outside my toolset, and forbidden).

## Remaining discrepancies and likely cause
- `overlapping_steps_per_case` +27.4%: **implementation/code-faithfulness defect** (`CONCURRENCY_JOIN = "end"` vs spec `"next"`), blocked pending the compiler fix above. Not a spec deviation, not window truncation, not small-sample noise (observed 1.571 is well below the sim mean 2.002 and outside the spec-implied band).
- Minor, within tolerance: `completed_cases` +13.3%, `wip_at_T` +17.9%, `cases_entered` +16.2% — small-sample / burst-timing variance; all within 20% and inside their PIs.
- Waiting by class: hbw sim 82.7 vs observed 144.8 s and vgr sim 41.3 vs observed 23.0 s are the largest class-level gaps, but these are not headline KPIs and are within the overall behavioural tolerance.

## QUESTIONS FOR USER
I **could not** patch the generated file. Neither the evaluator nor the coding agent has a file-write tool for `simulation.py`. File-access summary:

| Path | Evaluator (me) | Coding agent |
|---|---|---|
| `reports/simulation/simulation.py` | READ only (read_simulation_code) | READ only (read_simulation_code); WRITE only via compile_spec_to_simulation (regenerates, re-emits "end") |
| `src/genai4simpy_agent/compiler.py` | NO access (not in toolset; forbidden) | NO access (not in toolset; forbidden) |
| Simulation spec | READ (read_spec); WRITE (write_spec_section) — forbidden by rules and would not fix the hardcoded constant | READ (read_spec) |
| `reports/execution_results.md` | READ (read_execution_results) | WRITE (write_execution_results) |
| `reports/evaluation_report.md` | WRITE (write_evaluation_report) | — |

**Question:** Can a party with direct filesystem write access to `reports/simulation/simulation.py` apply the one-line edit (line 2759 → `CONCURRENCY_JOIN = SPEC.get("control_policies", {}).get("concurrency_join", "next")`) and re-run **without** re-invoking the compiler? If so, I will re-verify immediately and update this report to PASS (assuming `overlapping_steps_per_case` falls within tolerance). Otherwise, the durable fix must be the one-line change in `compiler.py` (see "Known compiler defect"), after which a re-compilation will produce correct code.
