# Control Policies

## Queue Disciplines

### hbw (Handling/Buffer Workstation) — Priority Queue
- **Discipline**: Priority (NOT FIFO)
- **Evidence**: FIFO agreement = 50.8% over 65 decision points; rejected
- **Best rule**: `case_age` (100% agreement), equivalent to `activity_priority`
- **Priority order**: `/hbw/store_empty_bucket` > `/hbw/unload`
- **Overtaking**: 122 instances of `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload`
- **Implementation**: Use `simpy.PriorityResource` with activity-based priority

### vgr (Vertical Gripper Robot) — FIFO Queue
- **Discipline**: FIFO
- **Evidence**: 100% FIFO agreement over 15 decision points
- **Implementation**: Standard `simpy.Resource`

### All Other Resource Classes — FIFO (Default)
- dm, hw, mm, ov, pm, sm, wt: No contention observed; FIFO assumed
- These resources show 100% extraneous waiting (resource idle while case waits), indicating hand-off/transport delays rather than queue contention

## Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0.0% | 47.1% |
| dm | 3.0 | 0.0% | 0.0% | 100.0% |
| hw | 3.1 | 0.0% | 0.0% | 100.0% |
| mm | 4.8 | 0.0% | 0.0% | 100.0% |
| ov | 5.0 | 0.0% | 0.0% | 100.0% |
| pm | 3.2 | 0.0% | 0.0% | 100.0% |
| sm | 2.5 | 0.0% | 0.0% | 100.0% |
| wt | 6.5 | 0.0% | 0.0% | 100.0% |

**Key findings**:
- `hbw` is the main bottleneck: mean wait 177.9s, with 26% prioritization (overtaking) and 50% extraneous (hand-off delays)
- `vgr` has moderate contention (53%) but short waits (19.4s mean)
- All other resources show 100% extraneous waiting: delays are caused by upstream hand-offs, not resource contention

## Release Control

- **Verdict**: Open (bursty releases)
- **Pattern**: 12 bursts, mean burst size 3.08 cases
- **Burst IAT**: 1.97s (mean), 1.08s (median)
- **Gap IAT**: 418.8s (mean), 416.8s (median)
- **Max WIP**: 9 cases
- **Time-averaged WIP**: 6.07 cases
- **WIP at release**: mean 5.03, median 5.0, range 0–8
- **Completion-triggered**: Only 10.8% of releases within 5s of completion (lift 3.3x over chance, but not dominant)

**Modelling guidance**: Use a bursty arrival process rather than a simple Poisson process. Model gap process between bursts and burst_size arrivals per burst.

## Intra-Case Concurrency

4 activity pairs show material overlap (next step starts before previous completes):

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

- **81.1%** of cases have at least one overlapping step pair
- **10.3%** of steps overlap with their predecessor
- **Mean overlapping steps per case**: 1.05 (all), 1.46 (completed cases)

**Modelling guidance**: These steps must be modelled as concurrent SimPy processes (or request the next resource before releasing the current one), not as a strictly sequential chain. The most prominent pattern is `store_empty_bucket` overlapping with `burn` and `vgr` — the system prepares the next station while the bucket is still being stored.

## Early Exits

24 of 37 cases (64.9%) are incomplete interior cases — they stop mid-process well inside the observation window (not window truncation). These represent real scrap, abandonment, or process failures.

| Variant | Early Exit Prob. | Exit Points |
|---------|------------------|-------------|
| WF_101 | 50.0% | /hbw/unload (failure) |
| WF_102 | 60.0% | /vgr/pick_up_and_transport, /mm/drill |
| WF_103 | 60.0% | /hw/human_review, /vgr/pick_up_and_transport |
| WF_104 | 100.0% | /vgr/pick_up_and_transport, /sm/sort |
| WF_105 | 50.0% | /sm/sort |
| WF_108 | 66.7% | /vgr/pick_up_and_transport, /sm/sort |
| WF_109 | 33.3% | /mm/deburr |
| WF_1106 | 83.3% | /dm/drill, /dm/cylindrical_drill |
| WF_1107 | 75.0% | /pm/punch_gill, /vgr/pick_up_and_transport, /hbw/unload |

## Initial State

- **WIP at window start**: 0 cases
- **Left-censored cases**: None
- **Initial state**: Empty system
