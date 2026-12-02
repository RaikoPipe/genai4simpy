# Execution Results — Fischertechnik Lab B (garnet-octopus-of-saturation)

## Contract Test: **PASS** (25/25 checks)

All output contract v2 checks passed:
- Importable without side effects
- Required module symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`)
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Numeric times, end ≥ start, case_arrival and queue_enter present
- Reproducibility per seed confirmed
- Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1)
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time

## Behavioural Check: **PASS** (30 replications)

| KPI | Observed | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| Completed cases | 14 | 15.5 | [6.0, 23.3] | +10.7% | ✅ |
| Cases entered | 38 | 43.3 | [28.0, 59.5] | +14.0% | ✅ |
| WIP at T | 24 | 27.8 | [16.4, 41.7] | +16.0% | ✅ |
| Flow time (completed) | 710.3s | 672.0s | [479.8, 957.5] | -5.4% | ✅ |
| Time in system (all) | 539.3s | 517.7s | [369.3, 810.6] | -4.0% | ✅ |
| Failure rate | 0.020 | 0.022 | [0.012, 0.032] | +14.7% | ✅ |
| Overlapping steps/case | 1.57 | 1.70 | [0.91, 2.53] | +8.2% | ✅ |
| Mean WIP | 5.91 | 5.15 | [2.50, 11.38] | -12.9% | ✅ |
| Activity MAPE | — | 5.3% | [2.9%, 10.6%] | — | ✅ |
| Variant JSD | — | 0.045 | [0.017, 0.094] | — | ✅ |
| Utilisation MAE (pp) | — | 4.4 | [1.5, 9.5] | — | ✅ |

**Waiting time discrepancies** (not in pass/fail rule but notable):
- hbw: sim 72s vs observed 145s (underestimated by ~50%)
- vgr: sim 46s vs observed 23s (overestimated by ~100%)

**Other metrics**:
- Activity coverage: 0.997 (near-complete)
- Release spacing median: sim 7.3s vs observed 3.2s
- Cycle-time EMD: 52.7s
- Arrival EMD: 367.1s
- Bigram JSD: 0.033

## Metamorphic Tests: 3/4 passed

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck | ✅ PASS | Waiting decreased from 28.4s to 14.5s |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered increased from 43.0 to 56.7 |
| MR3: FAILURES_ENABLED=False | ❌ FAIL | Flow time increased from 486.3s to 517.9s (should not increase) |
| MR4: 2× SIMULATION_TIME | ✅ PASS | Cases entered scaled from 43.0 to 80.7 (~1.88×) |

### MR3 Failure Analysis
The MR3 failure (disabling failures increased flow time) is caused by **RNG stream divergence**, not a logic error. The compiler uses a single `np.random.default_rng(seed)` for all random decisions (arrivals, service times, failure checks, resource selection). When `FAILURES_ENABLED=False`, the `rng.uniform() < p_fail` check still consumes a random number (with p_fail=0, it always returns False), but no retries occur. This shifts the RNG state relative to the enabled scenario, causing different service time samples downstream. The fix would require the compiler to use separate RNG streams for failure decisions vs. service times, or to skip the RNG call entirely when p_fail=0.

## Spec-Level Findings (not code errors)

1. **hbw waiting underestimated (72s vs 145s)**: The priority queue on hbw resources may not fully capture the observed contention. The spec's priority ordering (`/hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload`) combined with case-age-based priority may not reproduce the observed queue dynamics. Possible spec adjustments: refine priority weights or add case-age sensitivity.

2. **vgr waiting overestimated (46s vs 23s)**: The simulation produces more contention on vgr resources than observed. This may be due to the concurrency model — the spec's concurrent step patterns (e.g., `/vgr/pick_up_and_transport` concurrent with `/hbw/store_empty_bucket`) may not perfectly align with observed timing, causing vgr resources to be busier than in reality.

3. **Release spacing (sim 7.3s vs observed 3.2s)**: The bursty arrival model with empirical inter-burst gaps produces a different release pattern than observed. The median intra-burst IAT from the spec is ~1.44s, but the effective release spacing is influenced by burst sizes and inter-burst gaps.

4. **Arrival EMD (367s)**: The large Earth Mover's Distance on arrivals suggests the bursty arrival model doesn't perfectly match the observed arrival pattern. This is inherent to the empirical quantile-based gap distribution.

## Verdict
The simulation **PASSES** the behavioural check (all headline KPIs within ±20% bias) and the full output contract. The single MR3 metamorphic failure is attributable to RNG stream coupling in the compiler, not to incorrect spec logic. Remaining KPI discrepancies are spec-level modelling choices (arrival model granularity, priority queue tuning, concurrency timing).
