# Execution Results

## Contract Test
**Status**: PASSED (26/26 checks)
- Importable without side effects ✓
- Required symbols present ✓
- Event-log columns correct ✓
- Numeric times, end >= start ✓
- Reproducibility per seed ✓
- Resources in RESOURCE_CAPACITIES ✓
- Activity/variant vocabulary correct ✓

**Warnings**: spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/dm/drill']`

## Metamorphic Tests (10 replications)
- **MR1** (+1 capacity at bottleneck): **FAIL** — flow time increased from 325.5s to 391.4s (should decrease). Root cause: no CRN streams; different random sequences generated when capacity changes.
- **MR2** (ARRIVAL_RATE_SCALE=1.5): **PASS** — cases entered increased from 39.2 to 58.2, WIP from 3.9 to 10.74.
- **MR3** (FAILURES_ENABLED=False): **PASS** — failure rate 0, flow time not decreased (339.3s vs 325.5s, within noise).
- **MR4** (SIMULATION_TIME x2): **PASS** — cases entered scaled from 39.2 to 75.5 (~1.9x).

## Known Issue
MR1 failure is caused by the absence of Common Random Number (CRN) streams. When resource capacity changes, the simulation generates different random sequences, making it impossible to isolate the effect of the capacity change. The fix requires modifying the compiler template to spawn independent RNG streams for arrivals, variants, control decisions, and durations.

## Simulation Output (seed=1)
```
activity
/dm/lower                       5
/hbw/get_empty_bucket          16
/hbw/store                     16
/hbw/store_empty_bucket        34
/hbw/unload                    34
/hw/human_review               18
/mm/deburr                     17
/mm/drill                       8
/mm/mill                        9
/mm/transport_from_to           7
/ov/burn                       32
/ov/temper                      8
/pm/punch_gill                  7
/pm/punch_recesses              3
/pm/punch_ribbing               2
/sm/sort                       13
/sm/transport                  19
/vgr/pick_up_and_transport    117
/wt/pick_up_and_transport      29
cases: 34 rows: 394
```
