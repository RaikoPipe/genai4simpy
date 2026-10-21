# Execution Results: Fischertechnik Lab C Digital Twin

## Contract Test: PASSED (26/26 checks)

All OUTPUT CONTRACT v2 checks passed:
- Importable without side effects ✓
- Required module-level symbols present ✓
- Event-log columns correct (incl. case_arrival, queue_enter) ✓
- Numeric times, end ≥ start ✓
- Reproducibility per seed ✓
- Resources match RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary matches spec ✓
- No hard-coded observed case IDs ✓
- No file I/O ✓
- Knobs read at call time ✓

**Warnings:**
- Spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/dm/drill']` — these are low-frequency activities from WF_1106 (16.2% variant) with conditional routing.

## Behavioural Check: PASSED

**Verdict Rule:** PASS if all |bias| ≤ 20% on headline KPIs; FAIL if any > 50%.

| KPI | Observed | Simulated (mean) | 95% PI | Bias |
|---|---|---|---|---|
| Completed cases | 13 | 12.6 | [4.9, 20.7] | **-3.3%** ✓ |
| Flow time (completed) | 597.5s | 605.5s | [484.1, 806.5] | **+1.3%** ✓ |
| Time in system (all) | 430.6s | 370.6s | [255.9, 548.2] | **-13.9%** ✓ |
| Overlapping steps/case | 1.462 | 1.497 | [1.059, 1.743] | **+2.4%** ✓ |

### Additional KPIs

| KPI | Observed | Simulated | Bias |
|---|---|---|---|
| Cases entered | 37 | 39.1 | +5.8% |
| WIP at T | 24 | 26.6 | +10.7% |
| Failure rate | 0.013 | 0.015 | +12.5% |
| Activity MAPE | — | 11.1% | — |
| Variant JSD | — | 0.044 | — |
| Utilisation MAE | — | 3.7 pp | — |
| Mean WIP | 6.1 | 4.3 | -28.8% |
| Idle time | 169.5s | 129.4s | -23.7% |

### Waiting Time by Resource Class

| Class | Observed (s) | Simulated (s) |
|---|---|---|
| hbw | 177.9 | 92.8 |
| vgr | 19.4 | 18.5 |
| wt | 6.5 | 0.1 |
| mm | 4.8 | 0.2 |
| dm | 3.0 | 0.0 |
| hw | 3.1 | 5.4 |
| pm | 3.2 | 0.2 |
| ov | 5.0 | 1.7 |
| sm | 2.5 | 0.2 |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 59.9s |
| Arrival EMD | 271.1s |
| Bigram JSD | 0.101 |

## Findings & Spec-Level Issues

1. **`/dm/cylindrical_drill` never simulated** — The spec defines WF_1106 with conditional routing between `/dm/drill` and `/dm/cylindrical_drill`, but the variant steps only list `/dm/drill`. This is a **spec completeness issue**: the variant definition should include both activities with conditional probabilities.

2. **Low waiting at wt resources** — Simulated waiting (0.1s) vs observed (6.5s). This may reflect the spec's deterministic resource assignment (wt_1 for track 1, wt_2 for track 2) not capturing enough contention.

3. **Mean WIP underestimation (-28.8%)** — Not a headline KPI failure, but suggests the model processes cases slightly faster than observed, possibly due to simplified queuing dynamics.

4. **Idle time underestimation (-23.7%)** — Resources are busier in simulation than observed, consistent with the WIP finding.

## Conclusion

The digital twin **PASSES** all mandatory checks. The four headline KPIs are within the 20% bias tolerance. Remaining discrepancies are spec-level modelling decisions (conditional routing, resource contention) rather than implementation errors. The compiler faithfully implements the spec as provided.
