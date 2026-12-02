# Execution Results — Recompile After Early Exit Probability Update

## Contract Test
- **Status**: PASSED (26/26 checks)
- **Warnings**: `/dm/cylindrical_drill` activity never emitted in seed 1 (activity exists in spec but not triggered in this seed)

## Behavioural Check (30 replications)
- **Verdict**: PARTIAL
- **Bias summary**:
  - `completed_cases`: -16.4% (within 20% tolerance) ✓
  - `flow_time_completed_s`: -6.4% ✓
  - `time_in_system_all_s`: -27.7% ✗ (observed 435s outside 95% PI [238, 365])
  - `overlapping_steps_per_case`: +12.5% ✓

- **Key discrepancies**:
  - `time_in_system_all_s` under-simulated by 28% — cases complete faster than observed
  - Waiting at `hbw`: sim 69s vs observed 178s (model underestimates congestion)
  - Waiting at `vgr`: sim 9s vs observed 19s
  - Waiting at `wt`: sim 0s vs observed 7s
  - Median release spacing: sim 27s vs observed 2s (arrival pattern too spread out)
  - Variant mix JSD: 0.100 > 0.05 threshold
  - `idle_s` bias: -53% (sim 70s vs observed 149s)
  - `mean_wip` bias: -49% (sim 3.1 vs observed 6.1)

## Metamorphic Tests (10 replications)
- **Overall**: FAILED (1 of 4 relations failed)
  - **MR1** (capacity increase): **FAIL** — Adding +1 capacity at `hbw_2` decreased waiting (22.4→15.7s) but increased flow time (300.7→352.6s). This suggests a potential routing or sequencing issue where faster bottleneck processing changes downstream behavior.
  - **MR2** (arrival rate scale): **PASS** — 1.5x arrivals increased cases entered (34.8→53.8) and WIP (2.9→6.9).
  - **MR3** (failures disabled): **PASS** — Failure rate 0, flow time decreased (300.7→279.3s).
  - **MR4** (simulation time doubled): **PASS** — Cases entered roughly doubled (34.8→71.3).

## Impact of Early Exit Probability Changes
The corrected early exit probabilities have **not fully resolved** the KPI gaps:
- `completed_cases` bias improved to -16.4% (within tolerance)
- `flow_time_completed_s` is well-calibrated at -6.4%
- `time_in_system_all_s` remains the largest discrepancy at -27.7%, indicating cases are completing too quickly in the model relative to observed data

## Likely Spec-Level Causes
1. **Arrival pattern**: The 27s vs 2s release spacing suggests inter-arrival times in the spec are too large, causing cases to enter more sparsely than observed.
2. **Resource contention**: Underestimated waiting at `hbw`, `vgr`, and `wt` suggests resource capacities or service times may not fully capture observed congestion.
3. **Variant routing**: JSD of 0.100 indicates the variant distribution (possibly affected by early exit probabilities) still differs from observed.
4. **MR1 failure**: The counterintuitive flow time increase when adding capacity warrants investigation into resource wiring and activity sequencing in the spec.
