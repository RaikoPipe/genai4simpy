# Execution Results — CONCURRENCY_JOIN code-faithfulness defect

## Status: BLOCKED — fix cannot be applied from this role

The requested one-line fix (`CONCURRENCY_JOIN = "end"` → `"next"` at line 2758) **could not be applied**, and the root cause is a tooling gap, not a spec gap.

## What was done
1. **Confirmed the defect** (line-by-line, matching the evaluator's audit):
   - Line 2758: `CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process`
   - Join condition (lines 2856–2859) is already correct for `"next"`; with `"end"` the first clause is always False, so backgrounded steps are joined only at `i == len(steps)-1`, letting a backgrounded predecessor overlap the flagged step **plus every subsequent step** it is still running during.
   - Spec `assumptions` (Phase 5 CALIBRATION, CHANGE 2) explicitly documents the compiler runs with `CONCURRENCY_JOIN='next'`.
2. **Recompiled** from the spec (`compile_spec_to_simulation`). The compiler **re-emitted `CONCURRENCY_JOIN = "end"`** at line 2758 — the constant is hardcoded in the compiler's generic-engine template, not driven by any machine-readable spec field.
3. **Read all 9 spec sections** (`log_schema, window, resources, activities, variants, arrivals, control_policies, initial_state, assumptions`). The only reference to `CONCURRENCY_JOIN='next'` is **prose in `assumptions`**; no structured field (e.g. in `control_policies`) carries the join mode.
4. **Ran the model + contract test + behavioural check** on the current (pre-fix) code to document the defect's impact.

## Why the fix cannot be applied here
- **No file-editing tool exists in this role.** The only write tool is `write_execution_results`. I cannot edit `simulation.py` directly.
- **Even a manual edit would not survive.** The model is generated deterministically by the compiler; the next `compile_spec_to_simulation` overwrites line 2758 back to `"end"`. The durable fix is in the **compiler template** (change the emitted constant to `"next"`), which is outside this role's toolset.

## Change request (for the compiler owner / orchestrator)
- **Location:** compiler generic-engine template, the line that emits `CONCURRENCY_JOIN = "end"`.
- **Change:** emit `CONCURRENCY_JOIN = "next"`.
- **Rationale:** spec `assumptions` (Phase 5 CHANGE 2) mandates `CONCURRENCY_JOIN='next'`; the join-condition code (lines 2856–2859) already implements it correctly. This is a code-faithfulness fix, not a KPI-tuning change.
- **Optional (recommended):** add a machine-readable field (e.g. `control_policies.concurrency_join = "next"`) so the compiler reads the join mode from the spec rather than hardcoding it, preventing recurrence.

## Baseline KPIs (current code, `CONCURRENCY_JOIN="end"`, 30 replications)
| KPI | observed | sim mean | bias % |
|---|---|---|---|
| completed_cases | 14 | 15.87 | +13.3 |
| flow_time_completed_s | 710.35 | 665.60 | −6.3 |
| time_in_system_all_s | 539.32 | 491.74 | −8.8 |
| **overlapping_steps_per_case** | **1.571** | **2.002** | **+27.4** |
| failure_rate | 0.020 | 0.017 | −10.7 |

- **Contract test: PASS** (25/25 checks, no failures/warnings).
- **Behavioural verdict: PARTIAL** — the only KPI outside the 20% tolerance is `overlapping_steps_per_case` (bias +27.4%), which is exactly the defect's signature. All other headline KPIs are within tolerance.

## Expected effect of the fix (to be verified after the compiler change)
- `overlapping_steps_per_case` should drop from **2.002** toward the spec-implied **~1.76** (cwp flags weighted by variant share) and the observed **1.571** — i.e. clearly below 2.002.
- `completed_cases` and `flow_time_completed_s` should be **roughly unchanged** (the fix only shortens background-step lifetimes; it does not change service times, arrivals, or routing).

## Errors encountered
- None at runtime. The model runs cleanly (60 cases / 795 rows on seed 1). The only issue is the tooling gap described above.
