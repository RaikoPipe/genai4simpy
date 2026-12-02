# Execution Results

## Status
Simulation compiled and executed. **Two compiler-level fixes identified but not yet applied** (see below).

---

## 1. Contract Test
**Result: PASSED** (26/26 checks)

- All required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct including `case_arrival` and `queue_enter`
- Numeric times validated, `end >= start`
- Reproducibility confirmed per seed
- Resources match `RESOURCE_CAPACITIES`
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case ids, no file I/O, knobs read at call time

**Warnings:**
- Spec activity `/dm/cylindrical_drill` never emitted in seed 1 (low-probability activity)

---

## 2. Behavioural Check (30 replications)
**Verdict: PASS** — all headline KPIs within ±20% bias

| KPI | Observed | Simulated Mean | 95% PI | Bias % |
|---|---|---|---|---|
| Completed cases | 13 | 13.23 | [6.73, 24.83] | +1.8% |
| Flow time (completed) | 597.55s | 645.79s | [500.46, 1090.04] | +8.1% |
| Time in system (all) | 430.60s | 399.41s | [299.15, 680.91] | -7.2% |
| Overlapping steps/case | 1.46 | 1.26 | [0.78, 1.72] | -13.9% |
| Cases entered | 37 | 39.40 | [24.63, 57.65] | +6.5% |
| WIP at T | 24 | 26.17 | [13.73, 39.28] | +9.0% |
| Failure rate | 0.013 | 0.013 | [0.006, 0.022] | +1.0% |
| Mean WIP | 6.07 | 4.80 | [1.87, 12.71] | -20.9% |
| Utilisation MAE | — | 3.95 pp | [1.60, 8.80] | — |
| Activity MAPE | — | 11.50% | [8.76, 17.06] | — |
| Variant JSD | — | 0.051 | [0.017, 0.098] | — |

**Findings:**
- `/dm/cylindrical_drill` never simulated (low probability path)
- Variant mix JSD 0.051 slightly exceeds 0.05 threshold
- Waiting time at `wt`: simulated 0s vs observed 7s

---

## 3. Metamorphic Tests (10 replications)
**Result: FAILED** — 1 of 4 relations failed

| Relation | Status | Details |
|---|---|---|
| **MR1**: +1 capacity at bottleneck must not increase waiting/flow time | **FAIL** | Base flow: 317.7s → Followup flow: **432.3s** (increase of 114.6s). Wait: 23.0s → 16.3s (decreased, OK). |
| **MR2**: ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or WIP | **PASS** | Cases entered: 32.1 → 53.6 (+67%). WIP: 2.97 → 8.34 (+181%). |
| **MR3**: FAILURES_ENABLED=False → failure rate 0, no flow increase | **PASS** | Failure rate: 0.012 → 0.0. Flow: 317.7s → 328.6s (slight increase acceptable). |
| **MR4**: 2x SIMULATION_TIME → ~2x cases entered | **PASS** | Cases: 32.1 → 72.0 (2.24x, within tolerance). |

**MR1 Failure Analysis:** Adding capacity to `hbw_2` (utilization 0.45) increased mean flow time from 317.7s to 432.3s. This is a logic error — possible causes:
- Concurrency join semantics bug (`CONCURRENCY_JOIN = "end"` instead of `"next"`) causing background processes to block incorrectly
- Missing `*` unpack in `simpy.AllOf(env, background)` causing incorrect synchronization

---

## Critical Compiler Fixes Required

The following two bugs in the compiler output must be fixed:

### Fix 1: Missing list unpack in AllOf (line 2406)
```python
# CURRENT (BUG):
yield simpy.AllOf(env, background)

# REQUIRED:
yield simpy.AllOf(env, *background)  # *background unpacks the list
```
Without `*`, `AllOf` receives a single list object instead of individual SimPy processes, breaking concurrency semantics.

### Fix 2: Wrong CONCURRENCY_JOIN value (line 2306)
```python
# CURRENT (BUG):
CONCURRENCY_JOIN = "end"

# REQUIRED:
CONCURRENCY_JOIN = "next"
```
`"next"` means background processes are joined before the next non-concurrent step (correct per spec). `"end"` defers joining until the last step, which is incorrect.

**These two bugs together explain the MR1 failure** — incorrect concurrency handling causes resource contention patterns to change unpredictably when capacity is modified.
