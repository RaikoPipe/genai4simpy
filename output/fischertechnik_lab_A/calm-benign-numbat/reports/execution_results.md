# Execution Results

## Compilation
- **Status**: Success
- **Lines**: 2251
- **Spec**: Updated variants with higher early_exit_probability (0.85–0.90)

## Contract Test (OUTPUT CONTRACT v2)
- **Status**: PASSED (26/26 checks)
- **Warnings**: 
  - `/pm/punch_gill` and `/pm/punch_ribbing` not emitted in seed 1 (variants WF_104, WF_109 have probability 0.0667 each — may not be sampled in a single seed run)

## Metamorphic Tests (10 replications)
- **Overall**: 3/4 passed

| Relation | Status | Details |
|----------|--------|---------|
| MR1: +1 capacity at bottleneck | **FAIL** | Wait ↓ (39.9→26.5) but flow ↑ (319.9→398.1). Adding capacity at `hbw_2` reduced queue wait but increased overall flow time, possibly due to downstream congestion at shared resources (`vgr_1`, `ov_1`) or statistical noise. |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered ↑ (24.3→35.3), WIP ↑ (4.37→8.83) |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate = 0, flow time ↓ (319.9→277.8) |
| MR4: SIMULATION_TIME ×2 | PASS | Cases entered ~1.9× (24.3→45.9) |

## Key Observations
1. The MR1 failure warrants investigation — it may indicate that `hbw_2` is not the true bottleneck, or that the high early_exit_probability creates non-monotonic behavior where relieving one constraint shifts congestion downstream.
2. With early_exit_probability at 0.85–0.90, most cases (≈85–90%) exit before completing their workflow, which aligns with the observed 3 completed cases out of 18.
3. All contract checks pass, confirming the simulation.py structure is correct.
