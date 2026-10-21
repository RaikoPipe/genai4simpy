# Control Policies Spec

## Queue Disciplines

### hbw — Priority Queue (NOT FIFO)

- **FIFO agreement**: 50% over 66 decision points → **rejected**
- **Best rule**: `case_age` (98.5% agreement), equivalent to `activity_priority` (97%)
- **Priority order** (highest → lowest):
  1. `/hbw/store`
  2. `/hbw/get_empty_bucket`
  3. `/hbw/store_empty_bucket`
  4. `/hbw/unload`
- **Evidence**: `test_dispatching_rules` — hbw_fifo_agreement=0.5, case_age=0.985
- **Implementation**: Use `simpy.PriorityResource` with priority values matching the order above

### vgr — FIFO Queue

- **FIFO agreement**: 100% over 21 decision points
- **Evidence**: `test_dispatching_rules` — vgr_fifo_agreement=1.0
- **Implementation**: Standard FIFO queue

### Other Resource Classes — FIFO (Default)

All other classes (dm, hw, mm, ov, pm, sm, wt) show 0% contention and 0% prioritization.
Waiting is entirely extraneous (hand-off/transport delays). Default to FIFO.

## Waiting Time Decomposition

| Resource Class | Contention | Prioritization | Extraneous | Mean Wait (s) |
|---|---|---|---|---|
| hbw | 27.5% | 28.3% | 44.2% | 144.8 |
| vgr | 49.5% | 0% | 50.5% | 23.0 |
| wt | 0% | 0% | 100% | 4.7 |
| ov | 0% | 0% | 100% | 5.0 |
| mm | 0% | 0% | 100% | 4.9 |
| sm | 0% | 0% | 100% | 2.3 |
| hw | 0% | 0% | 100% | 2.9 |
| dm | 0% | 0% | 100% | 2.3 |
| pm | 0% | 0% | 100% | 1.9 |

## Release Control

- **Verdict**: Open (bursty releases)
- **Not completion-triggered**: Only 2.6% of releases within 5s of completion (no lift over chance)
- **Not WIP-capped**: WIP at release varies from 0 to 8 (mean 5.0, std 2.3)
- **Burst parameters**:
  - 14 bursts observed
  - Mean burst size: 2.7 cases
  - Burst IAT (within-burst spacing): mean 2.4 s
  - Gap IAT (between-burst spacing): mean 394.7 s
- **Max WIP**: 9 cases
- **Time-averaged WIP**: 5.91

## Intra-Case Concurrency

68.4% of cases show at least one pair of overlapping steps.

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Implementation**: Model these pairs as concurrent steps (next step starts before previous completes).

## Early Exit Policy

24 of 38 cases (63%) exit before reaching the terminal activity `/hbw/store`.
These are genuine early exits (scrap/abandonment), not window truncation.

| Exit Activity | Cases | Interpretation |
|---|---|---|
| `/hw/human_review` (success) | 10 | Failed quality review → scrap |
| `/ov/burn` (success) | 2 | Failed during burning → scrap |
| `/sm/sort` (success) | 2 | Failed during sorting → scrap |
| `/dm/cylindrical_drill` (success) | 1 | Failed during drilling → scrap |
| `/vgr/pick_up_and_transport` (failure) | 1 | Transport failure |
| `/hbw/unload` (failure) | 2 | Unload failure |
