# Evaluation Report — fischertechnik_lab_C (perky-sexy-owl)

**Status: FAIL** — behavioural check fails due to compiler template bug in `case_process`

**Date:** Phase 5 — Fix and Re-evaluate  
**Iterations:** 1 (coding agent unable to apply fix — no file-write tool available)

---

## Contract Test

| Check | Result |
|-------|--------|
| Total checks | 26/26 PASS |
| Importable without side effects | PASS |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | PASS |
| Event-log columns (case_arrival, queue_enter, etc.) | PASS |
| Numeric times, end ≥ start | PASS |
| Reproducibility per seed | PASS |
| Resources in RESOURCE_CAPACITIES | PASS |
| Activity/variant vocabulary | PASS |
| No trace replay, no file I/O | PASS |

**Verdict: PASS**

---

## Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias (%) | Status |
|-----|-------------|----------|--------|----------|--------|
| completed_cases | 13.0 | 12.87 | [5.45, 22.65] | -1.0% | PASS |
| flow_time_completed_s | 599.0 | 610.1 | [453.1, 953.5] | +1.9% | PASS |
| time_in_system_all_s | 435.1 | 390.2 | [259.9, 604.9] | -10.3% | PASS |
| overlapping_steps_per_case | 1.46 | 2.28 | [1.04, 3.07] | **+56.1%** | **FAIL** |
| failure_rate | 0.013 | 0.012 | [0.002, 0.026] | -6.3% | PASS |
| mean_wip | 6.10 | 4.91 | [1.25, 14.42] | -19.5% | PASS |
| activity_mape | — | 12.6 | [8.7, 23.0] | — | — |
| variant_jsd | — | 0.057 | [0.018, 0.143] | — | — |
| utilization_mae_pp | — | 4.83 | [1.78, 10.56] | — | — |

**Verdict: FAIL** — `overlapping_steps_per_case` bias 56.1% exceeds 50% threshold.

### Waiting Time by Resource Class

| Resource Class | Observed (s) | Sim (s) |
|---------------|-------------|---------|
| dm | 3.0 | 0.1 |
| hbw | 177.9 | 93.2 |
| hw | 3.1 | 3.7 |
| mm | 4.8 | 0.1 |
| ov | 5.0 | 2.6 |
| pm | 3.2 | 0.1 |
| sm | 2.5 | 0.1 |
| vgr | 19.4 | 28.7 |
| wt | 6.5 | 0.4 |

### Distances

| Metric | Value |
|--------|-------|
| cycle_time_emd_s | 90.6 |
| arrival_emd_s | 260.7 |
| bigram_jsd | 0.103 |

### Additional Findings
- Activities never simulated: `/dm/cylindrical_drill`
- Variant mix JSD 0.057 > 0.05
- Mean waiting at wt: sim 0 s vs observed 7 s
- Median case release spacing: sim 8 s vs observed 2 s

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck must not increase waiting/flow time | PASS | wait 23.9→15.6, flow 398.7→396.6 |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | PASS | cases 34.1→57.3, WIP 3.45→8.27 |
| MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased | PASS | fail 0.016→0.0, flow 398.7→348.6 |
| MR4: SIMULATION_TIME ×2 → cases entered roughly doubles | PASS | 34.1→77.5 (2.27×) |

**Verdict: PASS**

---

## Spec vs Evidence

No deviations found. The simulation spec is consistent with the discovery evidence.

---

## Root Cause Analysis

### `overlapping_steps_per_case` — 56.1% Bias (FAIL)

**Cause:** Compiler template bug in `case_process` function (simulation.py lines 2420-2446).

**Bug:** Background concurrent processes are only drained at the very last step of the case:
```python
if i == len(steps) - 1 and background:
    yield simpy.AllOf(env, background)
```

This causes concurrent processes to overlap with ALL subsequent sequential steps, not just their intended concurrent partner. Additionally, background processes are not drained on early exit or on failure.

**Fix required:** Drain `background` before each non-concurrent step, on early exit, on failure, and at loop end:
```python
# Before each non-concurrent step
if not nxt_concurrent and background:
    yield simpy.AllOf(env, background)
    background.clear()

# On early exit
if exit_after is not None and done >= exit_after:
    if background:
        yield simpy.AllOf(env, background)
    return

# On failure
if not ok:
    if background:
        yield simpy.AllOf(env, background)
    return

# At end of loop
if background:
    yield simpy.AllOf(env, background)
```

**Status:** Fix could not be applied — the coding agent lacks a file-write tool for simulation.py, and `compile_spec_to_simulation` regenerates the buggy code from the compiler template. The spec is correct; the fix is in the compiler template at `src/genai4simpy_agent/compiler.py`.

### Other Discrepancies (within tolerance)

- **completed_cases (-1.0%)**: Within PI, negligible bias.
- **flow_time_completed_s (+1.9%)**: Within PI, negligible bias.
- **time_in_system_all_s (-10.3%)**: Within PI, likely due to overlapping steps bug inflating simulated flow times differently than observed.
- **mean_wip (-19.5%)**: Within PI, borderline but acceptable.
- **variant_jsd (0.057)**: Slightly above 0.05 threshold but within PI.
- **Waiting time discrepancies**: Several resource classes show differences (hbw: 177.9 vs 93.2, vgr: 19.4 vs 28.7), likely secondary effects of the overlapping steps bug.

---

## Summary

| Test | Verdict |
|------|---------|
| Contract Test | PASS (26/26) |
| Behavioural Check | **FAIL** (overlapping_steps_per_case: +56.1% bias) |
| Metamorphic Tests | PASS (4/4) |
| Spec vs Evidence | No deviations |

**Overall: FAIL**

The simulation model is structurally correct (contract and metamorphic tests pass). The single behavioural failure is caused by a compiler template bug in the `case_process` function that prevents proper draining of concurrent background processes. The spec is correct; the fix requires updating the compiler template, not the spec or model parameters.
