# Execution Results

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: Spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/pm/punch_ribbing']`
- **Evidence**: `output/fischertechnik_lab_C/inscrutable-red-seal/reports/evidence/contract_test.json`

## Behavioural Check (30 replications)
- **Verdict**: PARTIAL
- **Rule**: PASS if all |bias| ≤ 20% on key KPIs; FAIL if any > 50%

### Key KPIs
| KPI | Observed | Sim Mean | Bias % | Tolerance |
|---|---|---|---|---|
| completed_cases | 13 | 14.43 | +11.0% | ≤20% ✓ |
| flow_time_completed_s | 597.5 | 618.6 | +3.5% | ≤20% ✓ |
| time_in_system_all_s | 430.6 | 388.2 | -9.8% | ≤20% ✓ |
| overlapping_steps_per_case | 1.46 | 2.17 | **+48.7%** | ⚠ Near FAIL |

### Other Notable KPIs
| KPI | Observed | Sim Mean | Bias % |
|---|---|---|---|
| cases_entered | 37 | 44.4 | +20.0% |
| wip_at_T | 24 | 30.0 | +24.9% |
| failure_rate | 0.013 | 0.005 | **-62.3%** |
| mean_wip | 6.07 | 5.38 | -11.3% |

### Findings
1. **failure_rate**: sim mean 0.005 vs observed 0.013 (bias -62%), observed value outside 95% PI [0.001, 0.011]
2. **activities never simulated**: `['/dm/cylindrical_drill']`
3. **mean waiting at wt**: sim 0s vs observed 7s
4. **largest utilisation deviations**: hbw_2 (15pp), vgr_1 (13pp), vgr_2 (7pp)

### Waiting Time by Resource Class
| Resource | Observed (s) | Sim (s) |
|---|---|---|
| dm | 3.0 | 0.0 |
| hbw | 177.9 | 99.6 |
| hw | 3.1 | 4.3 |
| mm | 4.8 | 0.1 |
| ov | 5.0 | 1.6 |
| pm | 3.2 | 0.1 |
| sm | 2.5 | 0.0 |
| vgr | 19.4 | 32.8 |
| wt | 6.5 | 0.1 |

### Distribution Distances
- Cycle-time EMD: 74.8s
- Arrival EMD: 299.2s
- Bigram JSD: 0.101

**Evidence**: `output/fischertechnik_lab_C/inscrutable-red-seal/reports/evidence/behavioural_check.json`

## Metamorphic Tests (10 replications)
- **Overall**: FAILED (2/4 relations failed)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck | **FAIL** | Flow time increased 341.8→422.7s (wait decreased 28.1→17.7s) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered 40.1→53.8, WIP 4.0→7.3 |
| MR3: FAILURES_ENABLED=False | **FAIL** | Flow time increased 341.8→366.8s (should not increase) |
| MR4: SIMULATION_TIME x2 | PASS | Cases entered 40.1→79.6 (~2x) |

**Evidence**: `output/fischertechnik_lab_C/inscrutable-red-seal/reports/evidence/metamorphic_tests.json`

## Root Cause Analysis

### Spec Elements Most Likely Responsible for Discrepancies

1. **overlapping_steps_per_case (+48.7% bias)**: The spec's activity routing may not correctly constrain parallelism. The compiler generates parallel step execution based on the spec's activity graph — if the spec allows more concurrent activities per case than observed, this KPI inflates.

2. **failure_rate (-62% bias)**: The spec's failure probability parameters may be set too low, or the failure mechanism may not trigger on the correct activities/resources.

3. **MR1 failure (flow time increases with +1 capacity)**: Suggests a resource wiring issue — adding capacity to `hbw_2` may be changing scheduling order in a way that delays downstream activities. This is a spec-level resource-to-activity mapping issue.

4. **MR3 failure (flow time increases when failures disabled)**: Counterintuitive result suggesting that failed attempts in the simulation are being handled in a way that actually reduces total flow time (e.g., failed attempts are shorter than successful ones, or the retry logic introduces delays not present in the base case).

5. **Waiting time mismatches (hbw, vgr, wt)**: The spec's resource capacity or activity duration distributions may not match observed contention patterns.

6. **Arrival EMD (299s)**: Large deviation suggests the spec's arrival process (inter-arrival times) differs significantly from observed data.
