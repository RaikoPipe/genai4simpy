# Execution Results

## Contract Test
**Status: PASS** (25/25 checks passed)
- Importable without side effects ✅
- Required symbols present ✅
- Event-log columns correct ✅
- Numeric times, end >= start ✅
- Reproducibility per seed ✅
- Resources in RESOURCE_CAPACITIES ✅
- Activity/variant vocabulary matches spec ✅
- No hard-coded observed case ids ✅

## Behavioural Check (30 replications)
**Status: PASS** (all headline KPIs within ±20% bias)

| KPI | Observed | Sim Mean | 95% PI | Bias % |
|-----|----------|----------|--------|--------|
| completed_cases | 14 | 14.17 | [6.7, 21.0] | +1.2% |
| flow_time_completed_s | 710.3 | 605.3 | [461.5, 926.0] | -14.8% |
| time_in_system_all_s | 539.3 | 442.5 | [348.4, 701.9] | -18.0% |
| overlapping_steps_per_case | 1.57 | 1.86 | [1.09, 2.81] | +18.2% |
| failure_rate | 0.02 | 0.02 | [0.006, 0.032] | +1.6% |
| cases_entered | 38 | 40.97 | [25.5, 59.8] | +7.8% |
| wip_at_T | 24 | 26.8 | [14.5, 41.0] | +11.7% |
| mean_wip | 5.91 | 4.20 | [1.92, 8.97] | -29.0% |

**Waiting time by resource class**:
- hbw: sim 63s vs observed 145s (underestimated)
- vgr: sim 43s vs observed 23s (overestimated)
- Other classes: close to observed

**Other metrics**:
- activity_mape: 5.99%
- variant_jsd: 0.037
- utilization_mae: 3.69 pp
- cycle_time_emd: 89.9s
- arrival_emd: 357.5s
- bigram_jsd: 0.034

**Findings**:
1. Activity coverage 0.99: some observed activities missing in rare replications
2. Mean waiting at hbw underestimated (63s vs 145s)
3. Median case release spacing too large (10s vs 3s)

## Metamorphic Tests (10 replications)
**Status: 3/4 passed, MR3 failed**

| Relation | Status | Details |
|----------|--------|---------|
| MR1: +1 capacity at bottleneck | ✅ PASS | Wait 22.9→16.1s, flow 398.7→323.8s (decreased as expected) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered 38.7→54.8, WIP 3.66→7.29 (increased as expected) |
| MR3: FAILURES_ENABLED=False | ❌ FAIL | Failure rate 0.02→0.0 ✅, but flow time 398.7→448.2s (increased, should not) |
| MR4: SIMULATION_TIME x2 | ✅ PASS | Cases entered 38.7→75.8 (~2x scaling) |

**MR3 Failure Analysis**: Disabling failures should not increase flow time. The current code treats `on_failure="none"` (skip step) and `on_failure="scrap"` (terminate case) identically — both return `False` terminating the case. When failures are disabled, more cases complete their full path including `/hbw/store_empty_bucket`, which adds duration that was previously skipped via case termination. This is a compiler bug in the `do_step` function.

## Pending Compiler Fixes
Two fixes are needed in the compiler source (`src/genai4simpy_agent/compiler.py`):

1. **on_failure="none" handling**: Replace the blanket `return False` for non-retry modes with proper handling:
   - `"none"` → return True (skip step, case continues)
   - `"scrap"` → return False (terminate case)
   - `"retry"` → add retry delay then continue loop

2. **CONCURRENCY_JOIN**: Change from `"end"` to `"next"` to join background concurrent steps before the next non-concurrent step, matching observed intra-case concurrency patterns.
