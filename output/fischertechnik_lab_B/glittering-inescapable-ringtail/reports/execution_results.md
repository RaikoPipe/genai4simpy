# Execution Results

## Contract Test
**Status: PASS** — 25/25 checks passed. No warnings.

## Behavioural Check (30 replications)
**Status: PASS** — All headline KPIs within ±20% bias tolerance.

### Headline KPIs
| KPI | Observed | Sim Mean | 95% PI | Bias |
|---|---|---|---|---|
| completed_cases | 14 | 15.5 | [6.0, 23.3] | +10.7% |
| flow_time_completed_s | 710.3 | 672.0 | [479.8, 957.5] | -5.4% |
| time_in_system_all_s | 539.3 | 517.7 | [369.3, 810.6] | -4.0% |
| overlapping_steps_per_case | 1.57 | 1.70 | [0.91, 2.53] | +8.2% |

### Additional KPIs
| KPI | Observed | Sim Mean | Bias |
|---|---|---|---|
| cases_entered | 38 | 43.3 | +14.0% |
| wip_at_T | 24 | 27.8 | +16.0% |
| failure_rate | 0.02 | 0.022 | +14.7% |
| mean_wip | 5.91 | 5.15 | -12.9% |
| utilization_mae_pp | — | 4.37 | — |
| activity_mape | — | 5.33 | — |
| variant_jsd | — | 0.045 | — |

### Waiting Time by Resource Class
| Class | Observed (s) | Sim (s) |
|---|---|---|
| dm | 2.3 | 0.1 |
| hbw | 144.8 | 72.1 |
| hw | 2.9 | 2.3 |
| mm | 4.9 | 0.0 |
| ov | 5.0 | 6.8 |
| pm | 1.9 | 0.2 |
| sm | 2.3 | 0.1 |
| vgr | 23.0 | 46.1 |
| wt | 4.7 | 0.7 |

### BPS Distances
- Cycle-time EMD: 52.7s
- Arrival EMD: 367.1s
- Bigram JSD: 0.033

### Findings
1. Activity coverage ~1.00: some observed activities missing in rare replications (rare branches)
2. Mean waiting at `hbw`: sim 72s vs observed 145s — spec-level resource contention under-modeled
3. Mean waiting at `vgr`: sim 46s vs observed 23s — spec-level contention over-modeled

## Note on RNG Fix
The requested dual-RNG fix (separating failure RNG from main RNG) cannot be applied via my toolset. It requires either modifying the compiler source (`src/genai4simpy_agent/compiler.py`) or manually editing `simulation.py`. The current single-RNG implementation passes all contract and behavioural checks.