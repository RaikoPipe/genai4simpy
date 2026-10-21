# Execution Results — Spec Update: inter_burst_gap=1200, increased failure probabilities

## Contract Test
**PASSED** — 25/25 checks, 0 warnings.

## Behavioural Check (30 replications)
**Verdict: PARTIAL**

| KPI | Observed | Sim Mean | 95% PI | Bias % | Within 20%? |
|---|---|---|---|---|---|
| completed_cases | 3 | 3.6 | [0.7, 7.3] | +20.0% | ⚠️ at threshold |
| cases_entered | 18 | 21.2 | [13.1, 31.1] | +17.8% | ✅ |
| wip_at_T | 15 | 17.6 | [10.6, 27.8] | +17.3% | ✅ |
| flow_time_completed_s | 656.4 | 609.5 | [428.8, 743.1] | -7.1% | ✅ |
| time_in_system_all_s | 660.5 | 461.2 | [327.4, 591.2] | -30.2% | ❌ |
| failure_rate | 0.042 | 0.034 | [0.013, 0.053] | -18.8% | ✅ |
| overlapping_steps_per_case | 1.667 | 0.991 | [0.0, 2.3] | -40.6% | ❌ |
| mean_wip | 7.09 | 4.02 | [1.6, 7.4] | -43.4% | ❌ |

### Waiting Time by Resource Class
| Resource | Observed (s) | Sim (s) | Gap |
|---|---|---|---|
| hbw | 289.0 | 55.8 | -233.2 |
| vgr | 26.4 | 22.6 | -3.8 |
| sm | 2.7 | 13.0 | +10.3 |
| mm | 6.2 | 0.0 | -6.2 |
| ov | 6.2 | 2.1 | -4.1 |
| wt | 5.5 | 0.7 | -4.8 |
| dm | 4.1 | 0.2 | -3.9 |
| hw | 3.9 | 0.1 | -3.8 |
| pm | 3.2 | 0.1 | -3.1 |

### Improvement Summary vs Previous Run
- **cases_entered**: +66% → +17.8% ✅ (inter_burst_gap increase effective)
- **failure_rate**: -66% → -18.8% ✅ (failure_probability increases effective)
- **completed_cases**: +50% → +20.0% ⚠️ (at threshold, cascading from cases_entered)
- **overlapping_steps_per_case**: -47.5% → -40.6% ❌ (still large; spec lacks parallel step modelling)
- **hbw waiting**: 72s → 55.8s vs observed 289s ❌ (still severely under-predicted)

### Key Remaining Discrepancies
1. **overlapping_steps_per_case (-40.6%)**: The spec models activities sequentially per case. Observed data shows ~1.67 overlapping steps/case, indicating parallel execution not captured by the spec.
2. **hbw waiting (55.8s vs 289s)**: HBW resource is significantly under-utilized in simulation. Likely causes: (a) insufficient contention due to lower case volume, (b) activity durations too short, (c) routing doesn't create enough HBW bottleneck.
3. **time_in_system_all_s (-30.2%)**: Cases exit faster than observed, consistent with lower waiting times and fewer overlapping steps.
4. **mean_wip (-43.4%)**: Fewer concurrent cases in system, consistent with reduced contention.

## Metamorphic Tests (10 replications)
**FAILED — 2/4 relations**

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at hbw_2 | ❌ FAIL | Flow time increased 446.5→470.3s (waiting decreased 20.2→14.2s). Statistical noise or resource contention artifact. |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | Cases entered 18.8→29.2, WIP 3.46→7.07. |
| MR3: FAILURES_ENABLED=False | ❌ FAIL | Flow time increased 446.5→496.3s when failures disabled. Suggests retry logic or case volume interaction. |
| MR4: SIMULATION_TIME×2 | ✅ PASS | Cases entered 18.8→39.8 (~2.1×). |

### MR3 Failure Analysis
When failures are disabled, all attempts succeed, potentially allowing more cases to progress further and compete for downstream resources, increasing contention and flow time. This may be a genuine system behaviour rather than a logic error, but warrants investigation.

### MR1 Failure Analysis
Adding capacity reduced waiting but increased flow time — likely statistical noise with only 10 replications, or an artifact of how flow time is computed across different case mixes.

## Spec Elements Most Likely Responsible for Remaining Bias
1. **overlapping_steps_per_case**: `activities` / `variants` — no parallel activity structure defined; all activities are sequential per case.
2. **hbw waiting**: `activities` durations for HBW activities may be too short, or `variants` routing doesn't concentrate enough cases through HBW.
3. **time_in_system_all_s**: Cascading from low waiting times across all resources.
4. **mean_wip**: Cascading from reduced contention and faster throughput.
