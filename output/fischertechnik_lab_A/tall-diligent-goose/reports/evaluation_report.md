# Evaluation Report — Fischertechnik Lab A

**Status**: FAIL (behavioural check)  
**Date**: 2025-01-15  
**Iterations**: 1 (compiler bug prevents fix)

---

## Executive Summary

The simulation model **passes contract and metamorphic tests** but **fails behavioural validation** due to a **compiler bug**: `CONCURRENCY_JOIN` is hardcoded to `"end"` despite the spec specifying `"next"` in `control_policies`. This eliminates all intra-case parallelism, causing severe KPI distortions.

The coding agent cannot fix this bug — it lacks file-write capability for `simulation.py` and the compiler itself hardcodes the wrong value.

---

## Contract Test

| Check | Result |
|-------|--------|
| Importable without side effects | ✅ PASS |
| Required symbols (ARRIVAL_RATE_SCALE, FAILURES_ENABLED, etc.) | ✅ PASS |
| Event-log columns (case_arrival, queue_enter, etc.) | ✅ PASS |
| Numeric times, end ≥ start | ✅ PASS |
| Reproducibility per seed | ✅ PASS |
| Resources in RESOURCE_CAPACITIES | ✅ PASS |
| Activity/variant vocabulary | ✅ PASS |
| No hard-coded observed case IDs | ✅ PASS |
| **Overall** | **✅ PASS (26/26)** |

---

## Behavioural Check (30 replications)

| KPI | Observed | Sim Mean | 95% PI | Bias | Status |
|-----|----------|----------|--------|------|--------|
| completed_cases | 3 | 14.5 | [10.7, 17.3] | +383% | ❌ FAIL |
| flow_time_completed_s | 657 | 1249 | [924, 1482] | +90% | ❌ FAIL |
| time_in_system_all_s | 662 | 1055 | [827, 1300] | +59% | ❌ FAIL |
| overlapping_steps_per_case | 1.67 | 0.94 | [0.5, 1.65] | -43% | ❌ FAIL |
| cases_entered | 18 | 26.9 | [16.0, 41.6] | +49% | ⚠️ |
| wip_at_T | 15 | 12.4 | [0.7, 30.8] | -17% | ✅ |
| failure_rate | 0.042 | 0.044 | [0.029, 0.064] | +5% | ✅ |
| activity_mape | — | 9.3% | [2.9%, 18.4%] | — | ✅ |
| variant_jsd | — | 0.076 | [0.023, 0.155] | — | ⚠️ |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) | Ratio |
|----------|-------------|---------|-------|
| vgr | 26.4 | 195.1 | 7.4x |
| hbw | 289.0 | 104.7 | 0.4x |
| sm | 2.7 | 7.3 | 2.7x |
| mm | 6.2 | 0.1 | 0.0x |
| ov | 6.2 | 2.2 | 0.4x |
| wt | 5.5 | 0.6 | 0.1x |
| dm | 4.1 | 0.1 | 0.0x |
| hw | 3.9 | 0.2 | 0.1x |
| pm | 3.2 | 0.5 | 0.2x |

### Distance Metrics

| Metric | Value |
|--------|-------|
| Cycle-time EMD | 590s |
| Arrival EMD | 227s |
| Bigram JSD | 0.104 |

---

## Metamorphic Tests (10 replications)

| Relation | Status | Detail |
|----------|--------|--------|
| MR1: +1 capacity at bottleneck → no increased waiting | ✅ PASS | Wait: 88.5→31.2s, Flow: 1071→628s |
| MR2: ARRIVAL_RATE_SCALE=1.5 → no decreased throughput | ✅ PASS | Cases: 27.7→33.8, WIP: 12.1→15.4 |
| MR3: FAILURES_ENABLED=False → zero failures, no increased flow | ✅ PASS | Fail: 0.043→0.0, Flow: 1071→955s |
| MR4: 2× SIMULATION_TIME → ~2× cases entered | ✅ PASS | Cases: 27.7→45.0 (1.6x) |

**Overall**: ✅ PASS (4/4)

---

## Spec vs Evidence Deviations

| Deviation | Impact |
|-----------|--------|
| All variants: early_exit_probability=0.0 vs observed 0.5–1.0 | 12 of 18 cases end mid-process; spec assumes all complete |
| Arrivals: spec implies ~27 cases vs observed 18 (+49%) | Over-counts completed cases |
| No early exits in spec despite 12/18 cases stopping mid-window | Artificially inflates throughput |

---

## Root Cause Analysis

### Primary: Compiler Bug — CONCURRENCY_JOIN

**Location**: `simulation.py` line 2048  
**Current**: `CONCURRENCY_JOIN = "end"`  
**Required**: `CONCURRENCY_JOIN = "next"` (from `control_policies.concurrency_join`)

**Impact**:
- Concurrent steps (e.g., `/hbw/store_empty_bucket || /ov/burn`) run in background until case ends instead of joining before the next non-concurrent step
- Eliminates intra-case parallelism → overlapping_steps_per_case drops from 1.67 to 0.94 (-43%)
- Creates artificial VGR bottleneck (195s vs 26s observed waiting)
- Inflates flow times by 90% and time-in-system by 59%

**Fix Status**: BLOCKED — coding agent cannot write simulation.py; compiler hardcodes "end"

### Secondary: Spec Deviations

1. **Early exits**: All variants have `early_exit_probability=0.0` despite observed 0.5–1.0. This causes the model to complete cases that should stop mid-window, inflating completed_cases.

2. **Arrival rate**: Spec generates ~27 cases vs observed 18. Combined with no early exits, this produces 14.5 completed cases vs observed 3.

---

## Remaining Discrepancies

| KPI | Bias | Cause |
|-----|------|-------|
| completed_cases | +383% | Compiler bug (no parallelism) + spec deviation (no early exits) + over-counted arrivals |
| flow_time_completed_s | +90% | Compiler bug (wrong concurrency semantics) |
| time_in_system_all_s | +59% | Compiler bug + arrival over-count |
| overlapping_steps_per_case | -43% | Compiler bug (CONCURRENCY_JOIN="end") |
| vgr waiting time | 7.4x | Compiler bug (concurrent steps don't free resources properly) |
| hbw waiting time | 0.4x | Spec deviation (no early exits changes resource demand pattern) |

---

## Recommendations

1. **Fix compiler**: Update compiler template to read `control_policies.concurrency_join` from spec and emit correct `CONCURRENCY_JOIN` value
2. **Correct spec**: Update variant early_exit_probability values to match observed evidence (0.5–1.0)
3. **Tune arrivals**: Reduce arrival rate to match observed 18 cases over window
4. **Re-run validation**: After compiler fix, re-run full test suite

---

## Verdict

| Test | Status |
|------|--------|
| Contract Test | ✅ PASS |
| Behavioural Check | ❌ FAIL |
| Metamorphic Tests | ✅ PASS |
| **Overall** | **❌ FAIL** |

**Blocker**: Compiler bug prevents fixing CONCURRENCY_JOIN. Manual intervention required.
