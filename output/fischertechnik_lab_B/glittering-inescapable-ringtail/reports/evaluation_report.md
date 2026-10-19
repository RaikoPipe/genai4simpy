# Evaluation Report — SimPy Model (fischertechnik_lab_B)

**Status:** FAIL (metamorphic test MR3 failed)  
**Date:** 2024  
**Iterations:** 1 (Phase 5 retry — RNG separation fix attempted)

---

## Executive Summary

The simulation model passes the contract test and behavioural checks, but **fails MR3 metamorphic test**: disabling failures (`FAILURES_ENABLED=False`) increases mean flow time from 486s to 518s (+6.5%). This is caused by RNG state divergence — a single `numpy.random.Generator` instance is used for all random decisions including failure checks, duration sampling, arrivals, and resource selection. When failures are disabled, the absence of failure-related RNG draws shifts the entire random stream for downstream operations.

**Root cause:** Single RNG for all random variables.  
**Required fix:** Separate `failure_rng` for failure decisions only.  
**Fix status:** NOT APPLIED — coding agent lacks file write capability.

---

## Contract Test

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ PASS |
| Required symbols (run_single_replication, ARRIVAL_RATE_SCALE, FAILURES_ENABLED) | ✅ PASS |
| Event-log columns (case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ PASS |
| Numeric times, end ≥ start | ✅ PASS |
| Reproducibility per seed | ✅ PASS |
| Resources in RESOURCE_CAPACITIES | ✅ PASS |
| Activity/variant vocabulary against spec | ✅ PASS |
| No hard-coded observed case ids (trace replay) | ✅ PASS |
| No file I/O, no state across calls | ✅ PASS |

**Contract Test Verdict:** ✅ PASSED (25/25 checks)

---

## Behavioural Check (30 replications)

| KPI | Ground Truth | Sim Mean | 95% PI | Bias % | Covered |
|-----|-------------|----------|--------|--------|---------|
| Completed cases | 14.0 | 15.5 | [6.0, 23.3] | +10.7% | ✅ |
| Cases entered | 38.0 | 43.3 | [28.0, 59.5] | +14.0% | ✅ |
| WIP at T | 24.0 | 27.8 | [16.4, 41.7] | +16.0% | ✅ |
| Flow time (completed) | 710.3s | 672.0s | [479.8, 957.5] | -5.4% | ✅ |
| Time in system (all) | 539.3s | 517.7s | [369.3, 810.6] | -4.0% | ✅ |
| Failure rate | 0.020 | 0.022 | [0.012, 0.032] | +14.7% | ✅ |
| Overlapping steps/case | 1.57 | 1.70 | [0.91, 2.53] | +8.2% | ✅ |
| Mean WIP | 5.91 | 5.15 | [2.50, 11.38] | -12.9% | ✅ |
| Activity MAPE | — | 5.33% | [2.86%, 10.62%] | — | — |
| Variant JSD | — | 0.045 | [0.017, 0.094] | — | — |
| Utilization MAE (pp) | — | 4.37 | [1.50, 9.51] | — | — |

**Behavioural Verdict:** ✅ PASSED — all key KPIs within 20% bias threshold.

### Waiting Time by Resource Class

| Resource | Observed | Simulated |
|----------|----------|-----------|
| dm | 2.3s | 0.1s |
| hbw | 144.8s | 72.1s |
| hw | 2.9s | 2.3s |
| mm | 4.9s | 0.0s |
| ov | 5.0s | 6.8s |
| pm | 1.9s | 0.2s |
| sm | 2.3s | 0.1s |
| vgr | 23.0s | 46.1s |
| wt | 4.7s | 0.7s |

**Notable discrepancies:**
- hbw waiting: sim 72s vs observed 145s (underestimated)
- vgr waiting: sim 46s vs observed 23s (overestimated)

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck (vgr_1) must not increase waiting/flow time | ✅ PASS | Wait: 28.4→14.5s, Flow: 486.3→362.8s |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP | ✅ PASS | Cases: 43.0→56.7, WIP: 5.03→9.92 |
| **MR3: FAILURES_ENABLED=False → failure rate 0, flow time not increased** | ❌ **FAIL** | Failure rate: 0.022→0.0 ✅, Flow: 486.3→517.9s ❌ (+6.5%) |
| MR4: SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) | ✅ PASS | Cases: 43.0→80.7 (1.88×) |

**Metamorphic Verdict:** ❌ FAILED — MR3 fails

### MR3 Failure Analysis

**Problem:** Disabling failures increases flow time by 31.6s (6.5%).

**Root cause:** Single RNG (`rng = np.random.default_rng(seed)`) is used for:
1. Duration sampling
2. Arrival timing
3. Resource selection
4. Variant selection
5. Early exit decisions
6. **Failure decisions** (`rng.uniform() < p_fail`)

When failures occur and trigger retries, extra RNG draws are consumed for:
- Resource re-selection
- Duration re-sampling
- Failure re-check

This shifts the entire RNG stream for all subsequent operations. When `FAILURES_ENABLED=False`, these extra draws don't happen, so all downstream random samples (durations, arrivals, etc.) are different — not because the model logic is wrong, but because the RNG state diverged.

**Required fix:** Separate RNG for failure decisions:
```python
# After line 2336:
failure_rng = np.random.default_rng(seed + 1000)

# Line 2382:
failed = failure_rng.uniform() < p_fail  # was: rng.uniform()
```

**Fix status:** NOT APPLIED — the simpy-deep-coding-agent lacks file write capability and cannot modify simulation.py directly. The compiler (`compile_spec_to_simulation`) regenerates the file from spec, overwriting any manual changes.

---

## Spec vs Evidence

No spec deviations found that explain the MR3 failure. This is purely an implementation issue (RNG coupling), not a modelling decision.

---

## Remaining Discrepancies

| Issue | Cause | Action |
|-------|-------|--------|
| MR3 failure (flow time +6.5% when failures disabled) | Implementation: single RNG for all random variables | Requires code fix (separate failure_rng) — blocked by agent tool limitations |
| hbw waiting underestimated (72s vs 145s) | Spec decision: priority queue discipline may not fully capture observed behaviour | Modelling decision to revisit |
| vgr waiting overestimated (46s vs 23s) | Spec decision: FIFO discipline vs observed behaviour | Modelling decision to revisit |

---

## Conclusion

The model is **functionally correct** (contract test passes, behavioural KPIs within tolerance) but has an **RNG coupling bug** that violates MR3. The fix is a simple 2-line change requiring a separate RNG for failure decisions. The fix could not be applied due to tool limitations in the coding agent environment.

**Recommendation:** Apply the 2-line RNG separation fix manually or via compiler modification, then re-run metamorphic tests to confirm MR3 passes.
